import React from "react";
import { StatusBadge } from "../components/StatusBadge";

export const TelemetryPage: React.FC = () => {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-base font-semibold tracking-wide text-[#C8D0DA]">
            TELEMETRY WORKSPACE
          </h1>
          <p className="text-xs text-[#788596]">
            Real-time WebSocket stream &amp; Parquet/HDF5 historical flight records.
          </p>
        </div>
        <StatusBadge status="NOT_INITIALISED" label="TELEMETRY STREAM: IDLE" />
      </div>

      <div className="rounded-lg border border-[#1E293B] bg-[#101827] p-5 text-xs text-[#788596]">
        No active simulation telemetry stream. Telemetry channels (Position, Velocity, Quaternion,
        Angular Rates, Thrust, Drag, Dynamic Pressure) will populate from the physics engine in
        Phase 5.
      </div>
    </div>
  );
};
