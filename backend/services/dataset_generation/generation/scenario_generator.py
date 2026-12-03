"""Deterministic scenario generator covering controlled educational categories."""
from datetime import datetime, timezone
from typing import List
import numpy as np
from ..schemas.dataset_config import DatasetGenerationConfig
from .flight_scenario import FlightScenario

_LAUNCH_SITES = [
    ("SDSC Sriharikota", 13.7199, 80.2304, 10.0, 102.0),
    ("Cape Canaveral", 28.5618, -80.5772, 3.0, 90.0),
    ("CSG Kourou", 5.236, -52.768, 14.0, 85.0),
    ("Vandenberg", 34.742, -120.5724, 112.0, 185.0),
]


def generate_scenarios(dataset_id: str, cfg: DatasetGenerationConfig) -> List[FlightScenario]:
    """Generate deterministic scenarios strictly within VYM-EDU-1 physical bounds."""
    rng = np.random.default_rng(cfg.dataset_seed)
    categories = cfg.scenario_categories or ["NOMINAL"]
    scenarios: List[FlightScenario] = []

    for i in range(cfg.scenario_count):
        cat = categories[i % len(categories)]
        scen_seed = int(rng.integers(1, 2**31 - 1))
        local_rng = np.random.default_rng(scen_seed)

        site_name, lat, lon, alt, az_base = _LAUNCH_SITES[0]
        elev = 86.0
        az = az_base
        payload = 150.0
        dur = cfg.duration_s
        dt = cfg.sample_dt_s
        wind_u, wind_v = 0.0, 0.0

        if cat == "VARIED_ATTITUDE":
            elev = float(local_rng.uniform(76.0, 89.0))
            az = float((az_base + local_rng.uniform(-25.0, 25.0)) % 360.0)
        elif cat == "VARIED_ANGULAR_RATE":
            elev = float(local_rng.uniform(80.0, 88.5))
        elif cat == "VARIED_LAUNCH_SITE":
            idx = int(local_rng.integers(0, len(_LAUNCH_SITES)))
            site_name, lat, lon, alt, az = _LAUNCH_SITES[idx]
        elif cat == "VARIED_WIND":
            wind_u = float(local_rng.uniform(-20.0, 20.0))
            wind_v = float(local_rng.uniform(-15.0, 15.0))
        elif cat == "VARIED_MASS":
            payload = float(local_rng.uniform(80.0, 240.0))
        elif cat == "VARIED_DURATION":
            dur = float(max(30.0, cfg.duration_s * local_rng.uniform(0.6, 1.0)))
        elif cat == "VARIED_SAMPLING":
            dt = float(local_rng.choice([0.5, 1.0, 2.0]))
        elif cat == "PERTURBED_OFF_NOMINAL":
            elev = float(local_rng.uniform(68.0, 75.0))
            wind_u = float(local_rng.uniform(-25.0, 25.0))

        scenarios.append(
            FlightScenario(
                dataset_id=dataset_id,
                scenario_id=f"scen-{i + 1:04d}",
                scenario_seed=scen_seed,
                scenario_category=cat,
                mission_type="EDUCATIONAL_SUBORBITAL",
                vehicle_name=cfg.vehicle_name,
                latitude_deg=lat,
                longitude_deg=lon,
                launch_altitude_m=alt,
                launch_azimuth_deg=az,
                launch_elevation_deg=elev,
                payload_mass_kg=payload,
                duration_s=dur,
                sample_dt_s=dt,
                integrator=cfg.integrator,
                rtol=cfg.rtol,
                atol=cfg.atol,
                environment_provider=cfg.environment_provider,
                wind_u_m_s=wind_u,
                wind_v_m_s=wind_v,
                parameter_notes={"launch_site": site_name, "generated_utc": datetime.now(timezone.utc).isoformat()},
            )
        )
    return scenarios
