import React from "react";
import { StatusBadge } from "../components/StatusBadge";

const DATASETS = [
  { name: "ERA5 Atmospheric Reanalysis", category: "Historical Reanalysis", status: "NOT CONNECTED" },
  { name: "NOAA GFS & IGRA Radiosonde", category: "Forecast / Observations", status: "NOT CONNECTED" },
  { name: "OPS-SAT Anomaly Benchmark", category: "Satellite Telemetry", status: "REGISTRY READY" },
  { name: "CloudSEN12", category: "Satellite Computer Vision", status: "REGISTRY READY" },
  { name: "WeatherBench 2", category: "Weather AI Benchmark", status: "REGISTRY READY" },
];

export const DataCenterPage: React.FC = () => {
  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-base font-semibold tracking-wide text-[#C8D0DA]">
          SCIENTIFIC DATA CENTER
        </h1>
        <p className="text-xs text-[#788596]">
          Dataset provenance registry. No bulk archives are downloaded automatically.
        </p>
      </div>

      <div className="space-y-2">
        {DATASETS.map((d) => (
          <div
            key={d.name}
            className="flex items-center justify-between rounded-lg border border-[#1E293B] bg-[#101827] px-4 py-3"
          >
            <div>
              <div className="text-sm font-medium text-[#C8D0DA]">{d.name}</div>
              <div className="font-mono text-[11px] text-[#788596]">{d.category}</div>
            </div>
            <StatusBadge
              status={d.status === "NOT CONNECTED" ? "NOT_CONNECTED" : "NOT_INITIALISED"}
              label={d.status}
            />
          </div>
        ))}
      </div>
    </div>
  );
};
