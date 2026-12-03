import React, { useEffect, useState } from "react";
import { Download, Radio } from "lucide-react";
import { StatusBadge } from "../components/StatusBadge";
import { api } from "../services/api";
import { useMissionStore } from "../stores/useMissionStore";
import type { TrajectorySample } from "../types/vyomastra";

const SparkChart: React.FC<{ title: string; values: number[]; unit: string; color: string }> = ({
  title,
  values,
  unit,
  color,
}) => {
  if (values.length < 2) return null;
  const min = Math.min(...values);
  const max = Math.max(...values);
  const span = max - min || 1;
  const pts = values
    .map((v, i) => {
      const x = (i / (values.length - 1)) * 280;
      const y = 76 - ((v - min) / span) * 68;
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");

  return (
    <div className="rounded-lg border border-[#1E293B] bg-[#101827] p-3">
      <div className="flex items-center justify-between font-mono text-[10px] text-[#788596]">
        <span>{title}</span>
        <span style={{ color }}>
          {values[values.length - 1].toFixed(2)} {unit}
        </span>
      </div>
      <svg viewBox="0 0 280 82" className="mt-2 h-20 w-full">
        <polyline fill="none" stroke={color} strokeWidth="2" points={pts} />
      </svg>
    </div>
  );
};

export const TelemetryPage: React.FC = () => {
  const simulationDetails = useMissionStore((s) => s.simulationDetails);
  const simulationResult = useMissionStore((s) => s.simulationResult);

  const [wsStatus, setWsStatus] = useState<"DISCONNECTED" | "CONNECTED" | "REPLAYING">("DISCONNECTED");
  const [wsFrames, setWsFrames] = useState<number>(0);
  const [streamNotice, setStreamNotice] = useState<string | null>(null);

  const simId = simulationDetails?.simulation_id ?? null;
  const samples: TrajectorySample[] = simulationResult?.samples ?? [];
  const latest = samples.length > 0 ? samples[samples.length - 1] : null;

  useEffect(() => {
    setWsFrames(0);
    setStreamNotice(null);
    if (!simId) {
      setWsStatus("DISCONNECTED");
      return;
    }

    const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
    const ws = new WebSocket(`${proto}//${window.location.host}/ws/telemetry/${simId}`);
    ws.onopen = () => setWsStatus("CONNECTED");
    ws.onmessage = (ev) => {
      setWsFrames((c) => c + 1);
      try {
        const frame = JSON.parse(ev.data as string);
        if (frame.stream_mode === "HISTORICAL_REPLAY") {
          setWsStatus("REPLAYING");
        }
        if (frame.payload?.notice) {
          setStreamNotice(String(frame.payload.notice));
        }
      } catch {
        // ignore malformed frame
      }
    };
    ws.onclose = () => setWsStatus("DISCONNECTED");
    ws.onerror = () => setWsStatus("DISCONNECTED");
    return () => ws.close();
  }, [simId]);

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-base font-semibold tracking-wide text-[#C8D0DA]">
            TELEMETRY WORKSPACE
          </h1>
          <p className="text-xs text-[#788596]">
            WebSocket stream (/ws/telemetry/&#123;id&#125;) &amp; PyArrow Parquet persistence.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <StatusBadge
            status={wsStatus === "DISCONNECTED" ? "NOT_CONNECTED" : "ONLINE"}
            label={`TELEMETRY CONNECTION: ${wsStatus}`}
          />
          {simulationDetails && (
            <StatusBadge
              status="ONLINE"
              label={`SIMULATION STATUS: ${simulationDetails.status}`}
            />
          )}
          {simId && (
            <a
              href={api.getTelemetryDownloadUrl(simId)}
              className="inline-flex items-center gap-1.5 rounded border border-[#C6A66B] bg-[#C6A66B]/15 px-3 py-1 font-mono text-[11px] text-[#C6A66B] hover:bg-[#C6A66B]/25"
            >
              <Download className="h-3.5 w-3.5" />
              PARQUET
            </a>
          )}
        </div>
      </div>

      {!simId ? (
        <div className="rounded-lg border border-[#1E293B] bg-[#101827] p-5 text-xs text-[#788596]">
          <div className="flex items-center gap-2 font-mono text-[#E5A94D]">
            <Radio className="h-4 w-4" /> TELEMETRY CONNECTION: DISCONNECTED
          </div>
          <p className="mt-2">
            Run a 6-DOF simulation in Mission Overview or 6-DOF Simulation to persist Parquet
            telemetry and inspect WebSocket replay/streaming channels.
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="rounded border border-[#1E293B] bg-[#101827] px-4 py-2.5 font-mono text-[11px] text-[#788596]">
            SIMULATION ID: <span className="text-[#C8D0DA]">{simId}</span> · WS FRAMES RECEIVED:{" "}
            <span className="text-[#83C8E8]">{wsFrames}</span> · PROVIDER:{" "}
            <span className="text-[#C6A66B]">{latest?.atmospheric_provider ?? "US_STANDARD_1976"}</span>
            {streamNotice && <span className="ml-3 text-[#E5A94D]">({streamNotice})</span>}
          </div>

          <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-4">
            <SparkChart
              title="ALTITUDE"
              values={samples.map((s) => s.altitude_m / 1000)}
              unit="km"
              color="#83C8E8"
            />
            <SparkChart
              title="VELOCITY"
              values={samples.map((s) => s.speed_m_s)}
              unit="m/s"
              color="#78B99A"
            />
            <SparkChart
              title="DYNAMIC PRESSURE"
              values={samples.map((s) => s.dynamic_pressure_pa / 1000)}
              unit="kPa"
              color="#E5A94D"
            />
            <SparkChart
              title="VEHICLE MASS"
              values={samples.map((s) => s.mass_kg)}
              unit="kg"
              color="#C6A66B"
            />
          </div>
        </div>
      )}
    </div>
  );
};
