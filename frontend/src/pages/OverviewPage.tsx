import React from "react";
import { EarthViewport } from "../components/EarthViewport";
import { useMissionStore } from "../stores/useMissionStore";
import { Link } from "react-router-dom";
import { ArrowRight, Play, RotateCcw } from "lucide-react";

export const OverviewPage: React.FC = () => {
  const missions = useMissionStore((s) => s.missions);
  const vehicles = useMissionStore((s) => s.vehicles);
  const activeMissionId = useMissionStore((s) => s.activeMissionId);
  const selectedLaunchSite = useMissionStore((s) => s.selectedLaunchSite);
  const simulationResult = useMissionStore((s) => s.simulationResult);
  const simulating = useMissionStore((s) => s.simulating);
  const runSimulation = useMissionStore((s) => s.runSimulation);
  const clearSimulation = useMissionStore((s) => s.clearSimulation);

  const activeMission = missions.find((m) => m.id === activeMissionId);
  const eduVehicle =
    vehicles.find((v) => v.is_complete_6dof_model)?.name ??
    "VYM-EDU-1 (Educational 6-DOF Reference)";

  const handleQuickRun = () => {
    void runSimulation({
      vehicle_name: eduVehicle,
      latitude_deg: selectedLaunchSite.latitude_deg,
      longitude_deg: selectedLaunchSite.longitude_deg,
      launch_altitude_m: selectedLaunchSite.altitude_m,
      launch_azimuth_deg: activeMission?.launch_azimuth_deg ?? 102.0,
      launch_elevation_deg: 86.0,
      payload_mass_kg: activeMission?.payload_mass_kg ?? 150.0,
      duration_s: 260.0,
      integrator: "RK45",
      sample_dt_s: 2.0,
      include_j2: true,
    });
  };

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

        {/* Live 6-DOF Simulation Controls */}
        <div className="flex items-center gap-2">
          <button
            type="button"
            disabled={simulating}
            onClick={handleQuickRun}
            className="inline-flex items-center gap-1.5 rounded border border-[#78B99A] bg-[#78B99A]/15 px-3 py-1.5 font-mono text-xs font-medium text-[#78B99A] hover:bg-[#78B99A]/25 disabled:opacity-50"
          >
            <Play className="h-3.5 w-3.5" />
            {simulating ? "RUNNING 6-DOF..." : "RUN 6-DOF (VYM-EDU-1)"}
          </button>
          <button
            type="button"
            disabled={!simulationResult}
            onClick={clearSimulation}
            className="inline-flex items-center gap-1.5 rounded border border-[#1E293B] bg-[#171F2C] px-2.5 py-1.5 font-mono text-xs text-[#788596] hover:text-[#C8D0DA] disabled:opacity-50"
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
