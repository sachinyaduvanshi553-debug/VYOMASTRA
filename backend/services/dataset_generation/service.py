"""Dataset Generation Service orchestrating reproducible 6-DOF dataset builds."""
from datetime import datetime, timezone
import logging
import subprocess
from typing import Dict, Optional
import pandas as pd

from .generation import extract_flight_samples, generate_scenarios, run_scenario_simulation
from .processing import assess_data_quality, fit_training_scaler, generate_multi_horizon_windows
from .schemas import DatasetGenerationConfig, DatasetMetadata
from .storage import (
    DatasetRegistry,
    read_dataset_metadata,
    read_dataset_quality,
    read_dataset_splits,
    write_dataset_bundle,
)
from .validation import (
    check_split_leakage,
    compute_distribution_summary,
    split_scenarios_deterministically,
    validate_dataset_schema,
)

logger = logging.getLogger(__name__)


def _get_git_commit() -> Optional[str]:
    try:
        out = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], stderr=subprocess.DEVNULL, text=True)
        return out.strip()
    except Exception:
        return None


class DatasetGenerationService:
    """Manages queued/running/completed synthetic 6-DOF dataset generation jobs."""

    def __init__(self, base_dir: str = "data/datasets") -> None:
        self.base_dir = base_dir
        self.registry = DatasetRegistry(base_dir=base_dir)
        self._jobs: Dict[str, DatasetMetadata] = {}
        self._cancelled: set[str] = set()

    def create_job(self, cfg: DatasetGenerationConfig) -> DatasetMetadata:
        slug = "".join(c if c.isalnum() or c in "-_" else "_" for c in cfg.dataset_name.lower()).strip("_")
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        dataset_id = f"{slug}_{stamp}"
        meta = DatasetMetadata(
            dataset_id=dataset_id,
            dataset_name=cfg.dataset_name,
            job_status="QUEUED",
            created_at_utc=datetime.now(timezone.utc).isoformat(),
            vehicle_name=cfg.vehicle_name,
            environment_source=cfg.environment_provider,
            dataset_seed=cfg.dataset_seed,
            sample_dt_s=cfg.sample_dt_s,
            input_history_s=cfg.input_history_s,
            prediction_horizons_s=cfg.prediction_horizons_s,
            scenario_count=cfg.scenario_count,
            git_commit=_get_git_commit(),
        )
        self._jobs[dataset_id] = meta
        return meta

    def execute_job(self, dataset_id: str, cfg: DatasetGenerationConfig) -> DatasetMetadata:
        meta = self._jobs[dataset_id]
        meta = meta.model_copy(update={"job_status": "RUNNING"})
        self._jobs[dataset_id] = meta

        try:
            scenarios = generate_scenarios(dataset_id, cfg)
            all_records = []
            manifest_rows = []

            for scen in scenarios:
                if dataset_id in self._cancelled:
                    meta = meta.model_copy(update={"job_status": "CANCELLED"})
                    self._jobs[dataset_id] = meta
                    return meta

                sim_res = run_scenario_simulation(scen)
                samples = extract_flight_samples(scen, sim_res)
                all_records.extend(s.model_dump() for s in samples)
                manifest_rows.append(
                    {
                        "scenario_id": scen.scenario_id,
                        "simulation_id": sim_res.simulation_id,
                        "scenario_category": scen.scenario_category,
                        "scenario_seed": scen.scenario_seed,
                        "latitude_deg": scen.latitude_deg,
                        "longitude_deg": scen.longitude_deg,
                        "launch_elevation_deg": scen.launch_elevation_deg,
                        "launch_azimuth_deg": scen.launch_azimuth_deg,
                        "payload_mass_kg": scen.payload_mass_kg,
                        "wind_u_m_s": scen.wind_u_m_s,
                        "wind_v_m_s": scen.wind_v_m_s,
                        "sample_count": len(samples),
                    }
                )

            df = pd.DataFrame(all_records)
            schema_ok, missing_cols = validate_dataset_schema(df)
            if not schema_ok:
                raise ValueError(f"Dataset schema validation failed; missing={missing_cols}")

            # Deterministic scenario-level splitting (zero simulation/scenario leakage)
            splits = split_scenarios_deterministically(
                [s.scenario_id for s in scenarios],
                cfg.train_ratio,
                cfg.val_ratio,
                cfg.dataset_seed,
            )
            train_df = df[df["scenario_id"].isin(splits["train"])].reset_index(drop=True)
            val_df = df[df["scenario_id"].isin(splits["validation"])].reset_index(drop=True)
            test_df = df[df["scenario_id"].isin(splits["test"])].reset_index(drop=True)

            leakage_ok, leakage_errs = check_split_leakage(train_df, val_df, test_df)
            if not leakage_ok:
                raise RuntimeError(f"Split leakage detected: {leakage_errs}")

            # Fit normalization scaler strictly on training split
            scaler_stats = fit_training_scaler(train_df)

            # Verify multi-horizon window availability on a representative training scenario
            sample_scen_df = train_df[train_df["scenario_id"] == splits["train"][0]]
            _, _, window_count = generate_multi_horizon_windows(
                sample_scen_df, cfg.input_history_s, cfg.prediction_horizons_s
            )

            quality = assess_data_quality(df)
            dist = compute_distribution_summary(df)
            quality_report = {
                "schema_valid": schema_ok,
                "leakage_free": leakage_ok,
                "representative_scenario_valid_windows": window_count,
                "numerical_quality": quality,
                "distributions": dist,
            }

            split_manifest = {
                "split_methodology": "SCENARIO_INDEPENDENT_DETERMINISTIC",
                "dataset_seed": cfg.dataset_seed,
                "ratios": {"train": cfg.train_ratio, "validation": cfg.val_ratio, "test": cfg.test_ratio},
                "scenario_splits": splits,
                "sample_counts": {"train": len(train_df), "validation": len(val_df), "test": len(test_df)},
                "leakage_free": leakage_ok,
            }

            meta = meta.model_copy(
                update={
                    "job_status": "COMPLETED",
                    "completed_at_utc": datetime.now(timezone.utc).isoformat(),
                    "total_samples": len(df),
                    "split_counts": {"train": len(train_df), "validation": len(val_df), "test": len(test_df)},
                    "validation_status": "VALIDATED" if quality["valid"] and leakage_ok else "FAILED_QUALITY",
                }
            )

            meta = write_dataset_bundle(
                self.base_dir,
                meta,
                train_df,
                val_df,
                test_df,
                pd.DataFrame(manifest_rows),
                split_manifest,
                scaler_stats,
                quality_report,
            )
            self._jobs[dataset_id] = meta
            return meta
        except Exception as exc:
            logger.exception("Dataset generation %s failed: %s", dataset_id, exc)
            meta = meta.model_copy(update={"job_status": "FAILED", "error_message": str(exc)})
            self._jobs[dataset_id] = meta
            return meta

    def list_datasets(self):
        disk = {m.dataset_id: m for m in self.registry.list_datasets()}
        for jid, jm in self._jobs.items():
            if jid not in disk or jm.job_status in ("QUEUED", "RUNNING", "FAILED"):
                disk[jid] = jm
        return sorted(disk.values(), key=lambda x: x.created_at_utc, reverse=True)

    def get_metadata(self, dataset_id: str) -> DatasetMetadata:
        if dataset_id in self._jobs and self._jobs[dataset_id].job_status != "COMPLETED":
            return self._jobs[dataset_id]
        try:
            return read_dataset_metadata(self.base_dir, dataset_id)
        except Exception:
            if dataset_id in self._jobs:
                return self._jobs[dataset_id]
            raise

    def get_quality(self, dataset_id: str):
        return read_dataset_quality(self.base_dir, dataset_id)

    def get_splits(self, dataset_id: str):
        return read_dataset_splits(self.base_dir, dataset_id)


_DATASET_SERVICE: Optional[DatasetGenerationService] = None


def get_dataset_service() -> DatasetGenerationService:
    global _DATASET_SERVICE
    if _DATASET_SERVICE is None:
        _DATASET_SERVICE = DatasetGenerationService()
    return _DATASET_SERVICE
