"""Vehicle and propulsion Pydantic schemas."""
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, ConfigDict


class StageConfig(BaseModel):
    stage_number: int = Field(..., ge=1, le=6)
    name: str
    propellant_type: Optional[str] = None
    engine_name: Optional[str] = None
    num_engines: Optional[int] = Field(default=None, ge=1)
    dry_mass_kg: Optional[float] = Field(default=None, ge=0.0)
    propellant_mass_kg: Optional[float] = Field(default=None, ge=0.0)
    thrust_vac_kn: Optional[float] = Field(default=None, ge=0.0)
    thrust_sl_kn: Optional[float] = Field(default=None, ge=0.0)
    isp_vac_s: Optional[float] = Field(default=None, ge=0.0)
    isp_sl_s: Optional[float] = Field(default=None, ge=0.0)
    burn_duration_s: Optional[float] = Field(default=None, ge=0.0)
    mass_flow_kg_s: Optional[float] = Field(default=None, ge=0.0)
    notes: Optional[str] = None


class VehicleBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    manufacturer: str = Field(..., min_length=1, max_length=120)
    category: str = Field(default="CUSTOM", max_length=64)
    num_stages: int = Field(..., ge=1, le=6)

    dry_mass_kg: Optional[float] = Field(default=None, ge=0.0)
    propellant_mass_kg: Optional[float] = Field(default=None, ge=0.0)
    max_payload_leo_kg: Optional[float] = Field(default=None, ge=0.0)
    reference_area_m2: Optional[float] = Field(default=None, ge=0.0)
    length_m: Optional[float] = Field(default=None, ge=0.0)
    diameter_m: Optional[float] = Field(default=None, ge=0.0)

    stages: List[StageConfig] = Field(default_factory=list)
    aerodynamic_coefficients: Optional[Dict[str, Any]] = None
    inertia_tensor: Optional[Dict[str, Any]] = None

    is_preset: bool = False
    is_complete_6dof_model: bool = False
    unavailable_parameters: List[str] = Field(default_factory=list)
    missing_data_explanation: Optional[str] = None
    data_source: str = Field(default="USER_CUSTOM", max_length=255)


class VehicleCreate(VehicleBase):
    pass


class VehicleResponse(VehicleBase):
    id: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
