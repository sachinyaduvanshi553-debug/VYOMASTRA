import React from "react";
import { StatusBadge } from "../components/StatusBadge";

export const ReportsPage: React.FC = () => {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-base font-semibold tracking-wide text-[#C8D0DA]">
            SCIENTIFIC REPORTS &amp; VALIDATION
          </h1>
          <p className="text-xs text-[#788596]">
            XAI explanations, simulation validation summaries, and mission reports.
          </p>
        </div>
        <StatusBadge status="NOT_INITIALISED" label="REPORTING: PHASE 11" />
      </div>

      <div className="rounded-lg border border-[#1E293B] bg-[#101827] p-5 text-xs text-[#788596]">
        No simulation runs have been executed yet. Scientific reports will be generated from
        verified physics outputs and evaluated models in Phase 11.
      </div>
    </div>
  );
};
