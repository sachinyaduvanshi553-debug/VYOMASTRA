"""Persistent dataset registry backed by disk metadata manifests."""
from pathlib import Path
from typing import List
from ..schemas.dataset_metadata import DatasetMetadata
from .dataset_reader import read_dataset_metadata


class DatasetRegistry:
    def __init__(self, base_dir: str = "data/datasets") -> None:
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def list_datasets(self) -> List[DatasetMetadata]:
        out: List[DatasetMetadata] = []
        if not self.base_dir.exists():
            return out
        for child in sorted(self.base_dir.iterdir(), reverse=True):
            if child.is_dir() and (child / "metadata.json").exists():
                try:
                    out.append(read_dataset_metadata(str(self.base_dir), child.name))
                except Exception:
                    continue
        return out
