"""Local JSON file cache for atmospheric profiles with TTL."""
import hashlib
import json
import time
from pathlib import Path
from typing import Optional
from ..schemas.atmospheric_profile import AtmosphericProfile


class AtmosphericCacheManager:
    """File-backed JSON cache with TTL expiration."""

    def __init__(self, cache_dir: str = "data/external/cache", ttl_s: int = 3600) -> None:
        self.cache_dir = Path(cache_dir)
        self.ttl_s = ttl_s
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _key_path(self, key: str) -> Path:
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()[:24]
        return self.cache_dir / f"{digest}.json"

    def get(self, key: str) -> Optional[AtmosphericProfile]:
        path = self._key_path(key)
        if not path.exists():
            return None
        try:
            age_s = time.time() - path.stat().st_mtime
            if age_s > self.ttl_s:
                return None
            payload = json.loads(path.read_text(encoding="utf-8"))
            profile = AtmosphericProfile.model_validate(payload)
            profile.metadata.cached = True
            return profile
        except Exception:
            return None

    def set(self, key: str, profile: AtmosphericProfile) -> None:
        path = self._key_path(key)
        path.write_text(profile.model_dump_json(indent=2), encoding="utf-8")
