"""VYOMASTRA research telemetry forecasting inference engine."""

import numpy as np
import pandas as pd
from scipy.optimize import least_squares


CONFIG = {
    "minimum_observations": 60,
    "maximum_gap_seconds": 0.1,
    "models": {
        "1s": {
            "name": "HUBER_40",
            "window": 40,
            "method": "huber",
            "horizon": 1.0,
        },
        "5s": {
            "name": "OLS_50",
            "window": 50,
            "method": "ols",
            "horizon": 5.0,
        },
    },
    "uncertainty": {
        "1s": {"altitude": 670.2895, "velocity": 0.50168},
        "5s": {"altitude": 751.6148, "velocity": 2.78682},
    },
}


class TelemetryValidationError(ValueError):
    """Raised when input telemetry violates the inference contract."""


def validate_telemetry(df):
    required = [
        "elapsed_time_s",
        "altitude_m",
        "velocity_m_s",
    ]

    if not isinstance(df, pd.DataFrame):
        raise TelemetryValidationError(
            "Expected a pandas DataFrame."
        )

    if not set(required).issubset(df.columns):
        raise TelemetryValidationError(
            "Required telemetry columns are missing."
        )

    if not CONFIG["minimum_observations"] <= len(df) <= 10000:
        raise TelemetryValidationError(
            "Telemetry must contain between 60 and 10000 observations."
        )

    # Preserve original order: never silently sort telemetry.
    data = df[required].copy()

    for column in required:
        data[column] = pd.to_numeric(
            data[column], errors="coerce"
        )

    if not np.isfinite(data.to_numpy(dtype=float)).all():
        raise TelemetryValidationError(
            "Telemetry contains non-finite values."
        )

    t = data["elapsed_time_s"].to_numpy(dtype=float)
    dt = np.diff(t)

    if np.any(dt <= 0):
        raise TelemetryValidationError(
            "Timestamps must be strictly increasing."
        )

    if np.any(dt > CONFIG["maximum_gap_seconds"] + 1e-9):
        raise TelemetryValidationError(
            "Telemetry contains a gap greater than 0.1 seconds."
        )

    if np.any(data["altitude_m"].to_numpy() < 0):
        raise TelemetryValidationError("Negative altitude detected.")

    if np.any(data["velocity_m_s"].to_numpy() < 0):
        raise TelemetryValidationError("Negative speed detected.")

    return data.reset_index(drop=True)


def regression(t, y, target_time, method):
    origin = float(t[-1])
    x = t - origin

    if method == "ols":
        slope, intercept = np.polyfit(x, y, 1)

    elif method == "huber":
        slope0, intercept0 = np.polyfit(x, y, 1)

        def residual(parameters):
            intercept, slope = parameters
            return intercept + slope * x - y

        result = least_squares(
            residual,
            [intercept0, slope0],
            loss="huber",
            f_scale=1.0,
            max_nfev=200,
        )

        intercept, slope = result.x

    else:
        raise ValueError("Unknown regression method.")

    prediction = intercept + slope * (target_time - origin)

    return float(prediction), float(slope)


class VyomastraInferenceEngine:
    """Research-grade altitude and speed magnitude forecaster."""

    def _forecast(self, telemetry, horizon):
        if horizon not in CONFIG["models"]:
            raise ValueError("Supported horizons are 1s and 5s.")

        df = validate_telemetry(telemetry)
        settings = CONFIG["models"][horizon]

        recent = df.tail(settings["window"])

        t = recent["elapsed_time_s"].to_numpy(dtype=float)
        target_time = float(t[-1]) + settings["horizon"]

        altitude, altitude_rate = regression(
            t,
            recent["altitude_m"].to_numpy(dtype=float),
            target_time,
            settings["method"],
        )

        velocity, velocity_rate = regression(
            t,
            recent["velocity_m_s"].to_numpy(dtype=float),
            target_time,
            settings["method"],
        )

        uncertainty = CONFIG["uncertainty"][horizon]

        return {
            "model": settings["name"],
            "target_time_s": target_time,
            "altitude_m": altitude,
            "velocity_m_s": velocity,
            "altitude_rate_m_s": altitude_rate,
            "velocity_rate_m_s2": velocity_rate,
            "altitude_interval_95": [
                altitude - uncertainty["altitude"],
                altitude + uncertainty["altitude"],
            ],
            "velocity_interval_95": [
                velocity - uncertainty["velocity"],
                velocity + uncertainty["velocity"],
            ],
        }

    def predict(self, telemetry):
        forecasts = {
            horizon: self._forecast(telemetry, horizon)
            for horizon in ("1s", "5s")
        }

        return {
            "platform": "VYOMASTRA",
            "status": "success",
            "forecasts": forecasts,
            "limitations": [
                "Forecasts cover altitude and speed magnitude only.",
                "Empirical intervals are not physical safety bounds.",
                "Calibration evidence comes from one validation flight.",
                "Not certified for launch or flight-control use.",
            ],
        }

    def forecast_one(self, telemetry, horizon):
        result = self._forecast(telemetry, horizon)

        return {
            "platform": "VYOMASTRA",
            "status": "success",
            "forecasts": {horizon: result},
            "limitations": [
                "Forecasts cover altitude and speed magnitude only.",
                "Empirical intervals are not physical safety bounds.",
                "Not certified for launch or flight-control use.",
            ],
        }

