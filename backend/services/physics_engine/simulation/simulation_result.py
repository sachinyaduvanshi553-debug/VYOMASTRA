"""Typed simulation result container."""
from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class SimulationResult:
    simulation_id: str
    status: str
    start_time_utc: str
    end_time_utc: str
    data_category: str
    vehicle_name: str
    solver_info: Dict[str, Any]
    summary: Dict[str, Any]
    events: List[Dict[str, Any]]
    warnings: List[str]
    samples: List[Dict[str, Any]]
    validation_metadata: Dict[str, Any] = field(default_factory=dict)
