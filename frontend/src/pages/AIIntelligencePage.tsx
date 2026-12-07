import React, { useState } from "react";
import { StatusBadge } from "../components/StatusBadge";
import { useMissionStore } from "../stores/useMissionStore";
import { api } from "../services/api";
import type { ForecastResponse } from "../types/forecast";

const MODELS = [
  { name: "Trajectory LSTM Baseline", phase: "Phase 7" },
  { name: "Trajectory GRU / Transformer / TFT", phase: "Phase 7" },
  { name: "Physics-Informed Neural Network (PINN)", phase: "Phase 7" },
  { name: "Anomaly Detection (OPS-SAT & Rocket)", phase: "Phase 8" },
];

function validateSamples(samples: {
  t_s: number;
  altitude_m: number;
  speed_m_s: number;
}[]): string | null {
  if (samples.length < 60) {
    return "At least 60 telemetry samples are required.";
  }

  if (samples.length > 10000) {
    return "The forecast API accepts a maximum of 10,000 samples.";
  }

  for (let i = 0; i < samples.length; i++) {
    const sample = samples[i];

    if (
      !Number.isFinite(sample.t_s) ||
      !Number.isFinite(sample.altitude_m) ||
      !Number.isFinite(sample.speed_m_s)
    ) {
      return "Telemetry contains non-finite values.";
    }

    if (sample.altitude_m < 0 || sample.speed_m_s < 0) {
      return "Negative altitude or speed detected.";
    }

    if (i > 0) {
      const dt = sample.t_s - samples[i - 1].t_s;

      if (dt <= 0) {
        return "Telemetry timestamps must be strictly increasing.";
      }

      if (dt > 0.100000001) {
        return "Telemetry interval exceeds 0.1 seconds. Rerun simulation using DENSE · 0.1 s mode.";
      }
    }
  }

  return null;
}

function Metric({
  label,
  value,
  unit,
}: {
  label: string;
  value: string;
  unit: string;
}) {
  return (
    <div className="rounded-md border border-[#1E293B] bg-[#080B12] p-3">
      <div className="text-[10px] font-mono text-[#788596]">{label}</div>
      <div className="mt-1 text-lg font-semibold text-[#C8D0DA]">
        {value}
      </div>
      <div className="text-[10px] text-[#788596]">{unit}</div>
    </div>
  );
}

export const AIIntelligencePage: React.FC = () => {
  const simulationResult = useMissionStore((s) => s.simulationResult);
  const simulationDetails = useMissionStore((s) => s.simulationDetails);

  const [forecast, setForecast] = useState<ForecastResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const samples = simulationResult?.samples ?? [];

  const runForecast = async () => {
    setError(null);
    setForecast(null);

    if (!simulationResult || samples.length === 0) {
      setError("Run a simulation first to generate telemetry.");
      return;
    }

    const validationError = validateSamples(samples);

    if (validationError) {
      setError(validationError);
      return;
    }

    setLoading(true);

    try {
      const result = await api.forecastTrajectory({
        flight_id: simulationDetails?.simulation_id,
        telemetry: samples.map((sample) => ({
          elapsed_time_s: sample.t_s,
          altitude_m: sample.altitude_m,
          velocity_m_s: sample.speed_m_s,
        })),
      });

      setForecast(result);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Forecast request failed."
      );
    } finally {
      setLoading(false);
    }
  };

  const formatNumber = (value: number) =>
    Number.isFinite(value)
      ? value.toLocaleString("en-IN", { maximumFractionDigits: 2 })
      : "N/A";

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-base font-semibold tracking-wide text-[#C8D0DA]">
            AI INTELLIGENCE &amp; ANOMALY DETECTION
          </h1>
          <p className="text-xs text-[#788596]">
            Predictive intelligence supports the authoritative 6-DOF physics engine.
          </p>
        </div>
        <StatusBadge status="NOT_TRAINED" label="NEURAL MODELS: NOT TRAINED" />
      </div>

      <section className="rounded-lg border border-[#1E293B] bg-[#101827] p-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-sm font-semibold text-[#C8D0DA]">
              TRAJECTORY FORECASTING ENGINE
            </h2>
            <p className="mt-1 text-xs text-[#788596]">
              Deterministic Huber/OLS regression baselines · 1s and 5s horizons
            </p>
          </div>

          <StatusBadge
            status={simulationResult ? "ONLINE" : "NOT_TRAINED"}
            label={simulationResult ? "SIMULATION DATA AVAILABLE" : "NO SIMULATION"}
          />
        </div>

        <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-3">
          <Metric
            label="TELEMETRY SAMPLES"
            value={samples.length.toLocaleString("en-IN")}
            unit="Available simulation samples"
          />
          <Metric
            label="FORECAST HORIZONS"
            value="1s / 5s"
            unit="Supported prediction intervals"
          />
          <Metric
            label="MAXIMUM GAP"
            value="0.1 s"
            unit="Required between observations"
          />
        </div>

        <div className="mt-4 flex flex-wrap items-center gap-3">
          <button
            type="button"
            onClick={runForecast}
            disabled={!simulationResult || loading}
            className="rounded-md border border-[#267D9B] bg-[#12394A] px-4 py-2 text-xs font-semibold tracking-wide text-[#B9E9F5] transition hover:bg-[#194D62] disabled:cursor-not-allowed disabled:opacity-40"
          >
            {loading ? "RUNNING FORECAST..." : "RUN TRAJECTORY FORECAST"}
          </button>

          <span className="text-[11px] text-[#788596]">
            Source: Latest simulation stored in VYOMASTRA
          </span>
        </div>

        {error && (
          <div className="mt-4 rounded-md border border-[#7D343A] bg-[#32191D] p-3 text-xs text-[#F0A5AA]">
            {error}
          </div>
        )}

        {forecast && (
          <div className="mt-5 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h3 className="text-xs font-semibold tracking-wide text-[#C8D0DA]">
                FORECAST RESULTS
              </h3>
              <StatusBadge status="ONLINE" label="FORECAST COMPLETED" />
            </div>

            {(["1s", "5s"] as const).map((horizon) => {
              const result = forecast.forecasts[horizon];

              return (
                <div
                  key={horizon}
                  className="rounded-md border border-[#1E293B] bg-[#0C1420] p-3"
                >
                  <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                    <span className="text-sm font-semibold text-[#B9E9F5]">
                      {horizon.toUpperCase()} FORECAST
                    </span>
                    <span className="font-mono text-[10px] text-[#788596]">
                      MODEL: {result.model}
                    </span>
                  </div>

                  <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                    <Metric
                      label="PREDICTED ALTITUDE"
                      value={formatNumber(result.altitude_m)}
                      unit="metres"
                    />
                    <Metric
                      label="PREDICTED SPEED"
                      value={formatNumber(result.velocity_m_s)}
                      unit="m/s"
                    />
                    <Metric
                      label="ALTITUDE EMPIRICAL INTERVAL"
                      value={`${formatNumber(result.altitude_interval_95[0])} – ${formatNumber(result.altitude_interval_95[1])}`}
                      unit="metres · empirical interval"
                    />
                    <Metric
                      label="SPEED EMPIRICAL INTERVAL"
                      value={`${formatNumber(result.velocity_interval_95[0])} – ${formatNumber(result.velocity_interval_95[1])}`}
                      unit="m/s · empirical interval"
                    />
                  </div>

                  <p className="mt-3 text-[10px] font-mono text-[#788596]">
                    Target time: {formatNumber(result.target_time_s)} s
                  </p>
                </div>
              );
            })}

            <div className="rounded-md border border-[#745D32] bg-[#292315] p-3">
              <h3 className="text-xs font-semibold text-[#E8CB86]">
                SCIENTIFIC LIMITATIONS
              </h3>
              <ul className="mt-2 list-disc space-y-1 pl-4 text-[11px] text-[#C9B98E]">
                {forecast.limitations.map((limitation, index) => (
                  <li key={index}>{limitation}</li>
                ))}
                <li>
                  These predictions do not represent a complete 6-DOF trajectory forecast.
                </li>
              </ul>
            </div>
          </div>
        )}
      </section>

      <section className="grid grid-cols-1 gap-3 md:grid-cols-2">
        {MODELS.map((model) => (
          <div
            key={model.name}
            className="rounded-lg border border-[#1E293B] bg-[#101827] p-4"
          >
            <div className="flex items-center justify-between gap-2">
              <span className="text-sm font-medium text-[#C8D0DA]">
                {model.name}
              </span>
              <StatusBadge status="NOT_TRAINED" label="NOT TRAINED" />
            </div>
            <div className="mt-2 font-mono text-[11px] text-[#788596]">
              Target Milestone: {model.phase} · MAE / RMSE: N/A
            </div>
          </div>
        ))}
      </section>
    </div>
  );
};
