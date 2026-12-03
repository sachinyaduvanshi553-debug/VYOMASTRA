"""SI unit documentation and lightweight conversion helpers."""

SI_UNITS_SPEC = {
    "time": "s",
    "position": "m",
    "velocity": "m/s",
    "acceleration": "m/s^2",
    "angle": "rad (internal) / deg (geodetic & UI)",
    "angular_velocity": "rad/s",
    "mass": "kg",
    "inertia": "kg*m^2",
    "force": "N",
    "moment": "N*m",
    "pressure": "Pa",
    "density": "kg/m^3",
    "temperature": "K",
}


def km_to_m(km: float) -> float:
    return km * 1000.0


def m_to_km(m: float) -> float:
    return m / 1000.0


def kn_to_n(kn: float) -> float:
    return kn * 1000.0
