export interface ForecastTelemetryPoint {
  elapsed_time_s: number;
  altitude_m: number;
  velocity_m_s: number;
}

export interface ForecastRequest {
  telemetry: ForecastTelemetryPoint[];
  flight_id?: string;
}

export interface ForecastHorizonResult {
  model: string;
  target_time_s: number;
  altitude_m: number;
  velocity_m_s: number;
  altitude_rate_m_s: number;
  velocity_rate_m_s2: number;
  altitude_interval_95: [number, number];
  velocity_interval_95: [number, number];
}

export interface ForecastResponse {
  platform: string;
  status: string;
  flight_id?: string | null;
  forecasts: {
    "1s": ForecastHorizonResult;
    "5s": ForecastHorizonResult;
  };
  limitations: string[];
}
