"""Base real-world data source interface."""
from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseRealDataSource(ABC):
    source_id: str
    source_name: str
    source_url: str
    license: str
    provenance_class: str

    @abstractmethod
    def get_catalog_entry(self) -> Dict[str, Any]:
        ...
