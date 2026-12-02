import React from "react";
import { StatusBadge } from "../components/StatusBadge";

export const OrbitalAnalysisPage: React.FC = () => {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-base font-semibold tracking-wide text-[#C8D0DA]">
            ORBITAL MECHANICS &amp; OPTIMISATION
          </h1>
          <p className="text-xs text-[#788596]">
            Keplerian elements, Hohmann transfers, CelesTrak TLEs, and PSO/GA trajectory optimisation.
          </p>
        </div>
        <StatusBadge status="NOT_INITIALISED" label="ORBITAL ENGINE: NOT INITIALISED" />
      </div>

      <div className="rounded-lg border border-[#1E293B] bg-[#101827] p-5 text-xs text-[#788596]">
        Orbital state conversion, analytical manoeuvres, and physics-evaluated PSO/DE optimisation
        will be implemented in Phase 9.
      </div>
    </div>
  );
};
