import React from "react";
import { StatusBadge } from "../components/StatusBadge";

export const SimulationPage: React.FC = () => {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-base font-semibold tracking-wide text-[#C8D0DA]">
            6-DOF SIMULATION WORKSPACE
          </h1>
          <p className="text-xs text-[#788596]">
            Authoritative rigid-body flight dynamics engine (ECI / ECEF / ENU / Body frames).
          </p>
        </div>
        <StatusBadge status="NOT_INITIALISED" label="SIMULATION ENGINE: NOT INITIALISED" />
      </div>

      <div className="rounded-lg border border-[#1E293B] bg-[#101827] p-5">
        <h2 className="font-mono text-xs font-semibold text-[#C6A66B] uppercase">
          Phase 3 Implementation Roadmap
        </h2>
        <p className="mt-2 text-xs text-[#788596]">
          No simulated flight states are fabricated in Phase 1/2. The 6-DOF solver (RK45 / DOP853,
          quaternion attitude propagation, gravity, atmosphere, aerodynamics, and mass depletion)
          will be implemented and validated against analytical test cases in Phase 3.
        </p>
      </div>
    </div>
  );
};
