"""Acquire real SpaceX webcast telemetry from shahar603/Telemetry-Data and build vyomastra_real_v1."""
import json
import sys
from pathlib import Path
import httpx
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from services.real_data.ingestion import register_raw_file  # noqa: E402
from services.real_data.processing import clean_and_flag_telemetry  # noqa: E402
from services.real_data.schemas import RealTelemetrySample  # noqa: E402
from services.real_data.validation import generate_real_data_quality_report  # noqa: E402

TARGET_FLIGHTS = [
    "ABS-2A",
    "Bangabandhu-1",
    "BulgariaSat-1",
    "DM-1",
    "EchoStar 23",
    "Eshail 2",
    "FormoSat-5",
    "GPS III SV01",
    "GovSat-1",
    "Hispasat 30W-6",
]


def main():
    raw_base = ROOT / "data" / "real" / "raw" / "spacex_telemetry"
    manifest_dir = ROOT / "data" / "real" / "manifests"
    export_dir = ROOT / "data" / "real" / "kaggle_export" / "vyomastra_real_v1"
    raw_base.mkdir(parents=True, exist_ok=True)
    export_dir.mkdir(parents=True, exist_ok=True)

    all_samples: list[RealTelemetrySample] = []
    flight_inventory = []

    with httpx.Client(timeout=20.0, follow_redirects=True) as client:
        for flight_name in TARGET_FLIGHTS:
            slug = flight_name.lower().replace(" ", "_")
            api_url = f"https://api.github.com/repos/shahar603/Telemetry-Data/contents/{flight_name}/JSON"
            r = client.get(api_url)
            if r.status_code != 200:
                print(f"Skipping {flight_name}: HTTP {r.status_code}")
                continue

            files = [f for f in r.json() if f["type"] == "file" and "raw.json" in f["name"].lower() and "stage2" not in f["name"].lower()]
            if not files:
                continue

            finfo = files[0]
            dl_url = finfo["download_url"]
            resp = client.get(dl_url)
            resp.raise_for_status()

            raw_path = raw_base / f"{slug}__{finfo['name'].replace(' ', '_')}"
            raw_path.write_bytes(resp.content)
            register_raw_file(
                raw_path,
                source_name="SpaceX Webcast Telemetry (shahar603/Telemetry-Data)",
                source_url=dl_url,
                license_name="Unlicense",
                provenance_class="VIDEO_EXTRACTED",
                manifest_dir=manifest_dir,
                flight_id=slug,
            )

            data = resp.json()
            if not isinstance(data, dict) or "time" not in data:
                continue

            times_arr = data.get("time", [])
            alt_arr = data.get("altitude", [])
            vel_arr = data.get("velocity", [])
            n_pts = min(len(times_arr), len(alt_arr), len(vel_arr))

            flight_samples: list[RealTelemetrySample] = []
            for idx in range(n_pts):
                try:
                    t_s = float(times_arr[idx])
                    alt_m = float(alt_arr[idx]) * 1000.0 if alt_arr[idx] is not None else None
                    vel_m_s = float(vel_arr[idx]) / 3.6 if vel_arr[idx] is not None else None
                except (ValueError, TypeError):
                    continue

                flight_samples.append(
                    RealTelemetrySample(
                        flight_id=slug,
                        vehicle_name="Falcon 9",
                        launch_provider="SpaceX",
                        elapsed_time_s=t_s,
                        altitude_m=alt_m,
                        velocity_m_s=vel_m_s,
                        flight_stage="STAGE_1",
                        source_name="SpaceX Webcast Telemetry (shahar603/Telemetry-Data)",
                        provenance_class="VIDEO_EXTRACTED",
                        measurement_method="Webcast OCR Telemetry Extraction",
                        observation_quality="VIDEO_OCR_EXTRACTED",
                    )
                )

            if flight_samples:
                cleaned, flags = clean_and_flag_telemetry(flight_samples)
                all_samples.extend(cleaned)
                times = [s.elapsed_time_s for s in cleaned]
                dt_med = float(np.median(np.diff(sorted(times)))) if len(times) > 1 else 0.0
                flight_inventory.append({
                    "flight_id": slug,
                    "launch_name": flight_name,
                    "filename": finfo["name"],
                    "sample_count": len(cleaned),
                    "duration_s": round(max(times) - min(times), 2),
                    "median_dt_s": round(dt_med, 3),
                    "flags": flags,
                })
                print(f"Acquired {flight_name}: {len(cleaned)} samples (dt={dt_med:.2f}s)")

    if not flight_inventory:
        raise RuntimeError("No SpaceX flights acquired.")

    fids = [f["flight_id"] for f in flight_inventory]
    rng = np.random.default_rng(42)
    perm = list(rng.permutation(fids))
    n = len(perm)
    n_train = max(1, int(round(n * 0.70)))
    n_val = max(1, int(round(n * 0.15)))
    if n_train + n_val >= n:
        n_train = max(1, n - 2)
        n_val = 1

    splits = {
        "train": [str(x) for x in perm[:n_train]],
        "validation": [str(x) for x in perm[n_train : n_train + n_val]],
        "test": [str(x) for x in perm[n_train + n_val :]],
    }

    df = pd.DataFrame([s.model_dump() for s in all_samples])
    for sp_name, sp_fids in splits.items():
        sub = df[df["flight_id"].isin(sp_fids)].reset_index(drop=True)
        pq.write_table(pa.Table.from_pandas(sub, preserve_index=False), export_dir / f"{sp_name}.parquet", compression="snappy")

    quality = generate_real_data_quality_report(all_samples)
    (export_dir / "flight_inventory.json").write_text(json.dumps(flight_inventory, indent=2), encoding="utf-8")
    (export_dir / "split_manifest.json").write_text(json.dumps(splits, indent=2), encoding="utf-8")
    (export_dir / "quality_report.json").write_text(json.dumps(quality, indent=2), encoding="utf-8")
    (export_dir / "feature_schema.json").write_text(
        json.dumps({"input_features": ["elapsed_time_s", "altitude_m", "velocity_m_s"], "target_features": ["altitude_m", "velocity_m_s"]}, indent=2),
        encoding="utf-8",
    )
    print(f"Exported vyomastra_real_v1: {len(df)} total samples across {len(flight_inventory)} flights.")


if __name__ == "__main__":
    main()
