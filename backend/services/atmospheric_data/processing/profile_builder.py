"""Unified atmospheric profile builder pipeline."""
import uuid
from typing import List
from ..schemas.atmospheric_metadata import AtmosphericMetadata
from ..schemas.atmospheric_profile import AtmosphericLevel, AtmosphericProfile
from .data_validation import validate_and_clean_levels
from .unit_conversion import compute_moist_air_density


def build_validated_profile(
    raw_levels: List[AtmosphericLevel],
    metadata: AtmosphericMetadata,
    profile_id: str | None = None,
) -> AtmosphericProfile:
    """Validate, sort, deduplicate, compute missing thermodynamic density, and construct profile."""
    cleaned, val_warnings = validate_and_clean_levels(raw_levels)
    enriched: List[AtmosphericLevel] = []
    missing_fields = set()

    for lvl in cleaned:
        rho = lvl.density_kg_m3
        if rho is None and lvl.pressure_pa is not None and lvl.temperature_k is not None:
            rho = compute_moist_air_density(lvl.pressure_pa, lvl.temperature_k, lvl.relative_humidity_pct)

        if lvl.temperature_k is None:
            missing_fields.add("temperature_k")
        if lvl.pressure_pa is None:
            missing_fields.add("pressure_pa")
        if rho is None:
            missing_fields.add("density_kg_m3")
        if lvl.wind_u_m_s is None or lvl.wind_v_m_s is None:
            missing_fields.add("wind_uv")

        enriched.append(lvl.model_copy(update={"density_kg_m3": rho}))

    if val_warnings:
        metadata.warnings.extend(val_warnings)

    min_alt = enriched[0].altitude_m if enriched else 0.0
    max_alt = enriched[-1].altitude_m if enriched else 0.0

    return AtmosphericProfile(
        profile_id=profile_id or str(uuid.uuid4()),
        metadata=metadata,
        levels=enriched,
        min_altitude_m=min_alt,
        max_altitude_m=max_alt,
        missing_fields_summary=sorted(missing_fields),
    )
