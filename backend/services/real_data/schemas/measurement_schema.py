"""Field-level measurement unit, frame, and availability metadata."""
from typing import Optional
from pydantic import BaseModel


class MeasurementFieldSpec(BaseModel):
    field_name: str
    unit: str
    reference_frame: str
    method: str
    available: bool
    uncertainty: Optional[str] = None
