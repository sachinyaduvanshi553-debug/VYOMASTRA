"""Zenodo Rocket Flight Database Source (record 20531977)."""
import csv
import io
import zipfile
from pathlib import Path
from typing import Any, Dict, List
from ..schemas.flight_metadata import RealFlightMetadata
from .base_source import BaseRealDataSource


class RocketFlightDatabaseSource(BaseRealDataSource):
    source_id = "rocket_flight_database"
    source_name = "Rocket Flight Database (Zenodo 20531977)"
    source_url = "https://zenodo.org/records/20531977"
    license = "CC-BY-4.0"
    provenance_class = "REAL_MEASURED"

    def get_catalog_entry(self) -> Dict[str, Any]:
        return {
            "source_id": self.source_id,
            "source_name": self.source_name,
            "source_url": self.source_url,
            "license": self.license,
            "provenance_class": self.provenance_class,
            "status": "ACQUIRED_LOCAL",
            "notes": "Contains measured peak apogee alongside simulator prediction fields (kept strictly separate).",
        }

    def parse_zip_archive(self, zip_path: Path) -> List[RealFlightMetadata]:
        flights: List[RealFlightMetadata] = []
        with zipfile.ZipFile(zip_path, "r") as zf:
            csv_names = [n for n in zf.namelist() if n.endswith(".csv")]
            if not csv_names:
                return flights
            raw_text = zf.read(csv_names[0]).decode("utf-8", errors="replace")
            reader = csv.DictReader(io.StringIO(raw_text))
            for idx, row in enumerate(reader):
                fid = str(row.get("flight_id") or row.get("Flight") or f"rfdb-{idx + 1:03d}")
                veh = str(row.get("vehicle") or row.get("Rocket") or row.get("rocket") or "Sounding/Model Rocket")
                meas_apogee = None
                sim_apogee = None
                for k, v in row.items():
                    kl = (k or "").lower()
                    if not v:
                        continue
                    try:
                        val = float(v)
                    except ValueError:
                        continue
                    if "meas" in kl or "actual" in kl or "apogee" in kl and "sim" not in kl:
                        if meas_apogee is None:
                            meas_apogee = val
                    elif "sim" in kl or "pred" in kl:
                        if sim_apogee is None:
                            sim_apogee = val

                flights.append(
                    RealFlightMetadata(
                        flight_id=fid,
                        vehicle_name=veh,
                        launch_provider="Rocket Flight Database Contributors",
                        source_name=self.source_name,
                        provenance_class="REAL_MEASURED",
                        measured_apogee_m=meas_apogee,
                        simulator_predicted_apogee_m=sim_apogee,
                        license=self.license,
                    )
                )
        return flights
