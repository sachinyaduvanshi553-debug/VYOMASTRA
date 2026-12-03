"""SpaceX Webcast Telemetry Source (shahar603/Telemetry-Data)."""
from typing import Any, Dict, List
from ..schemas.telemetry_schema import RealTelemetrySample
from .base_source import BaseRealDataSource


class SpaceXTelemetrySource(BaseRealDataSource):
    source_id = "spacex_webcast"
    source_name = "SpaceX Webcast Telemetry (shahar603/Telemetry-Data)"
    source_url = "https://github.com/shahar603/Telemetry-Data"
    license = "Unlicense"
    provenance_class = "VIDEO_EXTRACTED"

    def get_catalog_entry(self) -> Dict[str, Any]:
        return {
            "source_id": self.source_id,
            "source_name": self.source_name,
            "source_url": self.source_url,
            "license": self.license,
            "provenance_class": self.provenance_class,
            "status": "ACCESSIBLE",
            "notes": "Video-extracted Stage 1 & Stage 2 elapsed time, altitude, velocity.",
        }

    def parse_telemetry_rows(
        self,
        rows: List[Dict[str, Any]],
        flight_id: str,
        vehicle_name: str = "Falcon 9",
        stage: str = "STAGE_1",
    ) -> List[RealTelemetrySample]:
        samples: List[RealTelemetrySample] = []
        for r in rows:
            t_s = r.get("time") or r.get("elapsed_time_s")
            if t_s is None:
                continue
            samples.append(
                RealTelemetrySample(
                    flight_id=flight_id,
                    vehicle_name=vehicle_name,
                    launch_provider="SpaceX",
                    elapsed_time_s=float(t_s),
                    altitude_m=float(r["altitude"]) * 1000.0 if r.get("altitude") is not None else None,
                    velocity_m_s=float(r["velocity"]) / 3.6 if r.get("velocity") is not None else None,
                    flight_stage=stage,
                    source_name=self.source_name,
                    provenance_class="VIDEO_EXTRACTED",
                    measurement_method="OCR / Launch Webcast Telemetry Extraction",
                    observation_quality="VIDEO_OCR_EXTRACTED",
                )
            )
        return samples
