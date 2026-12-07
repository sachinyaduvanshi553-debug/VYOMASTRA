import React from "react";
import { StatusBadge } from "../components/StatusBadge";

const MODELS = [
  { name: "Trajectory LSTM Baseline", phase: "Phase 7", status: "NOT TRAINED" },
  { name: "Trajectory GRU / Transformer / TFT", phase: "Phase 7", status: "NOT TRAINED" },
  { name: "Physics-Informed Neural Network (PINN)", phase: "Phase 7", status: "NOT TRAINED" },
  { name: "Anomaly Detection (OPS-SAT & Rocket)", phase: "Phase 8", status: "NOT TRAINED" },
];

export const AIIntelligencePage: React.FC = () => {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-base font-semibold tracking-wide text-[#C8D0DA]">
            AI INTELLIGENCE &amp; ANOMALY DETECTION
          </h1>
          <p className="text-xs text-[#788596]">
            AI enhances the authoritative 6-DOF physics engine; never replaces it.
          </p>
        </div>
        <StatusBadge status="NOT_TRAINED" label="AI MODEL: NOT TRAINED" />
      </div>

      <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
        {MODELS.map((m) => (
          <div key={m.name} className="rounded-lg border border-[#1E293B] bg-[#101827] p-4">
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium text-[#C8D0DA]">{m.name}</span>
              <StatusBadge status="NOT_TRAINED" label={m.status} />
            </div>
            <div className="mt-2 font-mono text-[11px] text-[#788596]">
              Target Milestone: {m.phase} · MAE / RMSE / Calibration: N/A
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
