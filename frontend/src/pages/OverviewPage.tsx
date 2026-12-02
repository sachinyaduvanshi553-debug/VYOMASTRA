import React from "react";
import { EarthViewport } from "../components/EarthViewport";
import { useMissionStore } from "../stores/useMissionStore";
import { Link } from "react-router-dom";
import { ArrowRight, Play, RotateCcw, Square } from "lucide-react";

export const OverviewPage: React.FC = () => {
  const missions = useMissionStore((s) => s.missions);
  const vehicles = useMissionStore((s) => s.vehicles);
  const activeMissionId = useMissionStore((s) => s.activeMissionId);
  const activeMission = missions.find((m) => m.id === activeMissionId);

  return (
    <div className="flex h-full flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-base font-semibold tracking-wide text-[#C8D0DA]">
            MISSION CONTROL OVERVIEW
          </h1>
          <p className="text-xs text-[#788596]">
            Central 3D Earth viewport &amp; platform readiness summary.
          </p>
        </div>

        {/* Simulation Controls (disabled until Phase 3 physics engine is initialized) */}
        <div className="flex items-center gap-2">
          <button
            type="button"
            disabled
            title="6-DOF Physics Engine not yet initialised (Phase 3)"
            className="inline-flex cursor-not-allowed items-center gap-1.5 rounded border border-[#1E293B] bg-[#171F2C] px-3 py-1.5 font-mono text-xs text-[#788596] opacity-60"
          >
            <Play className="h-3.5 w-3.5" />
            RUN 6-DOF
          </button>
          <button
            type="button"
            disabled
            className="inline-flex cursor-not-allowed items-center gap-1.5 rounded border border-[#1E293B] bg-[#171F2C] px-2.5 py-1.5 font-mono text-xs text-[#788596] opacity-60"
          >
            <Square className="h-3.5 w-3.5" />
            STOP
          </button>
          <button
            type="button"
            disabled
            className="inline-flex cursor-not-allowed items-center gap-1.5 rounded border border-[#1E293B] bg-[#171F2C] px-2.5 py-1.5 font-mono text-xs text-[#788596] opacity-60"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            RESET
          </button>
        </div>
      </div>

      {/* Central 3D Earth Viewport */}
      <div className="min-h-[420px] flex-1">
        <EarthViewport />
      </div>

      {/* Bottom Summary Cards */}
      <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
        <div className="rounded border border-[#1E293B] bg-[#101827] p-3">
          <div className="font-mono text-[10px] tracking-wider text-[#788596] uppercase">
            Configured Missions
          </div>
          <div className="mt-1 flex items-baseline justify-between">
            <span className="font-mono text-xl font-semibold text-[#83C8E8]">
              {missions.length}
            </span>
            <Link
              to="/mission-config"
              className="inline-flex items-center gap-1 text-xs text-[#4FA7B5] hover:underline"
            >
              Configure <ArrowRight className="h-3 w-3" />
            </Link>
          </div>
          <div className="mt-1 text-xs text-[#788596]">
            {activeMission ? `Active: ${activeMission.mission_identifier}` : "No active mission"}
          </div>
        </div>

        <div className="rounded border border-[#1E293B] bg-[#101827] p-3">
          <div className="font-mono text-[10px] tracking-wider text-[#788596] uppercase">
            Vehicle Registry
          </div>
          <div className="mt-1 flex items-baseline justify-between">
            <span className="font-mono text-xl font-semibold text-[#C6A66B]">
              {vehicles.length}
            </span>
            <Link
              to="/vehicle-config"
              className="inline-flex items-center gap-1 text-xs text-[#4FA7B5] hover:underline"
            >
              Inspect <ArrowRight className="h-3 w-3" />
            </Link>
          </div>
          <div className="mt-1 text-xs text-[#788596]">
            Documented educational presets &amp; custom models
          </div>
        </div>

        <div className="rounded border border-[#1E293B] bg-[#101827] p-3">
          <div className="font-mono text-[10px] tracking-wider text-[#788596] uppercase">
            Scientific Provenance
          </div>
          <div className="mt-1 font-mono text-xs text-[#78B99A]">
            STRICT NON-FABRICATION ACTIVE
          </div>
          <div className="mt-1 text-xs text-[#788596]">
            All uninitialized engines &amp; models display honest idle status.
          </div>
        </div>
      </div>
    </div>
  );
};
