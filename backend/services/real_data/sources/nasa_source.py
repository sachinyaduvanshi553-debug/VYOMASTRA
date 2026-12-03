"""NASA Sounding Rocket & Space-Track / CelesTrak Reference Sources."""
from typing import Any, Dict
from .base_source import BaseRealDataSource


class NASASoundingRocketSource(BaseRealDataSource):
    source_id = "nasa_sounding_rocket"
    source_name = "NASA Sounding Rocket Program"
    source_url = "https://www.nasa.gov/wp-content/uploads/2023/09/soundingrocketprogramhandbook.pdf"
    license = "U.S. Government / Formal Research Request"
    provenance_class = "REAL_MEASURED"

    def get_catalog_entry(self) -> Dict[str, Any]:
        return {
            "source_id": self.source_id,
            "source_name": self.source_name,
            "source_url": self.source_url,
            "license": self.license,
            "provenance_class": self.provenance_class,
            "status": "MANUAL_IMPORT_REQUIRED",
            "notes": "Raw flight telemetry requires formal research request; use local CSV/JSON import workflow.",
        }


class SpaceTrackOrbitalSource(BaseRealDataSource):
    source_id = "spacetrack_celestrak"
    source_name = "Space-Track / CelesTrak Orbital TLE"
    source_url = "https://celestrak.org/"
    license = "Public / Space-Track Terms"
    provenance_class = "REAL_PUBLISHED"

    def get_catalog_entry(self) -> Dict[str, Any]:
        return {
            "source_id": self.source_id,
            "source_name": self.source_name,
            "source_url": self.source_url,
            "license": self.license,
            "provenance_class": self.provenance_class,
            "status": "POST_INSERTION_ORBITAL_ONLY",
            "notes": "TLE orbital elements are for post-insertion orbital analysis only, never ascent telemetry.",
        }
