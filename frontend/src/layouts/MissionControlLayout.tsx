import React from "react";
import { NavLink, Outlet } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  Brain,
  CloudSun,
  Compass,
  Cpu,
  Database,
  FileText,
  Gauge,
  Globe,
  Image,
  LayoutDashboard,
  MapPin,
  Orbit,
  Rocket,
  Settings,
  Sliders,
} from "lucide-react";
import { useMissionStore } from "../stores/useMissionStore";
import { StatusBadge } from "../components/StatusBadge";

const TOP_NAV_LINKS = [
  { to: "/", label: "Mission Control" },
  { to: "/simulation", label: "Simulation" },
  { to: "/ai-intelligence", label: "AI Intelligence" },
  { to: "/orbital", label: "Orbital Mechanics" },
  { to: "/weather", label: "Weather Intelligence" },
  { to: "/data-center", label: "Data Center" },
  { to: "/settings", label: "System Status" },
];

const SIDEBAR_ITEMS = [
  { to: "/", label: "Overview", icon: LayoutDashboard },
  { to: "/mission-config", label: "Mission Configuration", icon: Sliders },
  { to: "/vehicle-config", label: "Vehicle Configuration", icon: Rocket },
  { to: "/launch-site", label: "Launch Site", icon: MapPin },
  { to: "/simulation", label: "Trajectory Designer", icon: Compass },
  { to: "/simulation", label: "6-DOF Simulation", icon: Cpu },
  { to: "/telemetry", label: "Live Telemetry", icon: Activity },
  { to: "/ai-intelligence", label: "AI Prediction", icon: Brain },
  { to: "/ai-intelligence", label: "Anomaly Detection", icon: AlertTriangle },
  { to: "/orbital", label: "Orbital Analysis", icon: Orbit },
  { to: "/orbital", label: "Optimisation", icon: Gauge },
  { to: "/weather", label: "Weather Intelligence", icon: CloudSun },
  { to: "/weather", label: "Image Intelligence", icon: Image },
  { to: "/reports", label: "Reports", icon: FileText },
  { to: "/settings", label: "Settings", icon: Settings },
];

export const MissionControlLayout: React.FC = () => {
  const health = useMissionStore((s) => s.health);
  const systemStatus = useMissionStore((s) => s.systemStatus);
  const missions = useMissionStore((s) => s.missions);
  const activeMissionId = useMissionStore((s) => s.activeMissionId);
  const simulationResult = useMissionStore((s) => s.simulationResult);
  const error = useMissionStore((s) => s.error);

  const activeMission = missions.find((m) => m.id === activeMissionId) ?? null;
  const lastSample =
    simulationResult && simulationResult.samples.length > 0
      ? simulationResult.samples[simulationResult.samples.length - 1]
      : null;

  return (
    <div className="flex h-screen flex-col bg-[#080B12] text-[#C8D0DA]">
      {/* Top Navigation */}
      <header className="flex h-12 shrink-0 items-center justify-between border-b border-[#1E293B] bg-[#101827] px-4">
        <div className="flex items-center gap-6">
          <div className="flex items-center gap-2.5">
            <Globe className="h-5 w-5 text-[#C6A66B]" />
            <div>
              <span className="font-mono text-sm font-bold tracking-[0.2em] text-[#C8D0DA]">
                VYOMASTRA
              </span>
              <span className="ml-2 hidden font-mono text-[10px] text-[#788596] xl:inline">
                6-DOF TRAJECTORY &amp; AI PLATFORM
              </span>
            </div>
          </div>

          <nav className="hidden items-center gap-1 lg:flex">
            {TOP_NAV_LINKS.map((item) => (
              <NavLink
                key={item.label}
                to={item.to}
                className={({ isActive }) =>
                  `rounded px-2.5 py-1 text-xs font-medium transition-colors ${
                    isActive
                      ? "bg-[#171F2C] text-[#83C8E8]"
                      : "text-[#788596] hover:text-[#C8D0DA]"
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
        </div>

        <div className="flex items-center gap-3">
          {error ? (
            <StatusBadge status="UNAVAILABLE" label="API: DISCONNECTED" />
          ) : (
            <StatusBadge
              status={health?.status === "ok" ? "ONLINE" : "UNAVAILABLE"}
              label={`API: ${health?.status === "ok" ? "ONLINE" : "CHECKING"}`}
            />
          )}
          <span className="hidden font-mono text-[11px] text-[#788596] sm:inline">
            v{health?.version ?? "0.1.0-alpha"}
          </span>
        </div>
      </header>

      {/* Main 3-Column Body */}
      <div className="flex min-h-0 flex-1">
        {/* Left Sidebar */}
        <aside className="hidden w-56 shrink-0 overflow-y-auto border-r border-[#1E293B] bg-[#101827] p-2.5 md:block">
          <div className="mb-2 px-2 font-mono text-[10px] font-semibold tracking-wider text-[#788596] uppercase">
            Mission Operations
          </div>
          <nav className="space-y-0.5">
            {SIDEBAR_ITEMS.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.label}
                  to={item.to}
                  end={item.to === "/"}
                  className={({ isActive }) =>
                    `flex items-center gap-2.5 rounded px-2.5 py-1.5 text-xs transition-colors ${
                      isActive
                        ? "border-l-2 border-[#C6A66B] bg-[#171F2C] font-medium text-[#C8D0DA]"
                        : "text-[#788596] hover:bg-[#171F2C]/60 hover:text-[#C8D0DA]"
                    }`
                  }
                >
                  <Icon className="h-3.5 w-3.5 shrink-0 text-[#4FA7B5]" />
                  <span className="truncate">{item.label}</span>
                </NavLink>
              );
            })}
          </nav>
        </aside>

        {/* Center Viewport */}
        <main className="min-w-0 flex-1 overflow-y-auto bg-[#080B12] p-4">
          <Outlet />
        </main>

        {/* Right Status Panel */}
        <aside className="hidden w-72 shrink-0 overflow-y-auto border-l border-[#1E293B] bg-[#101827] p-3 xl:block">
          <div className="space-y-3">
            <div className="rounded border border-[#1E293B] bg-[#171F2C] p-3">
              <div className="font-mono text-[10px] tracking-wider text-[#788596] uppercase">
                Active Mission
              </div>
              {activeMission ? (
                <div className="mt-1.5 space-y-1">
                  <div className="text-sm font-semibold text-[#C8D0DA]">{activeMission.name}</div>
                  <div className="font-mono text-[11px] text-[#C6A66B]">
                    {activeMission.mission_identifier} · {activeMission.mission_type}
                  </div>
                  <div className="text-xs text-[#788596]">
                    Vehicle: {activeMission.vehicle_name}
                  </div>
                </div>
              ) : (
                <div className="mt-1.5 text-xs text-[#788596]">
                  No mission selected. Configure one in Mission Configuration.
                </div>
              )}
            </div>

            <div className="rounded border border-[#1E293B] bg-[#171F2C] p-3">
              <div className="mb-2 font-mono text-[10px] tracking-wider text-[#788596] uppercase">
                Engine &amp; Model Readiness
              </div>
              <div className="space-y-2">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-[#788596]">6-DOF Physics</span>
                  <StatusBadge
                    status={simulationResult ? "ONLINE" : systemStatus ? "ONLINE" : "NOT_INITIALISED"}
                    label={simulationResult ? "SIMULATED" : systemStatus ? "READY" : "CHECKING"}
                  />
                </div>
                <div className="flex items-center justify-between text-xs">
                  <span className="text-[#788596]">AI Trajectory</span>
                  <StatusBadge
                    status={systemStatus?.ai_model_status ?? "NOT_TRAINED"}
                    label="NOT TRAINED"
                  />
                </div>
                <div className="flex items-center justify-between text-xs">
                  <span className="text-[#788596]">Anomaly Model</span>
                  <StatusBadge status="NOT_TRAINED" label="NOT TRAINED" />
                </div>
                <div className="flex items-center justify-between text-xs">
                  <span className="text-[#788596]">Live Weather</span>
                  <StatusBadge status="NOT_CONNECTED" label="NOT CONNECTED" />
                </div>
              </div>
            </div>

            <div className="rounded border border-[#1E293B] bg-[#171F2C] p-3">
              <div className="mb-2 font-mono text-[10px] tracking-wider text-[#788596] uppercase">
                {simulationResult ? "Flight Summary (Simulated)" : "Flight State (Idle)"}
              </div>
              <div className="grid grid-cols-2 gap-2 font-mono text-xs">
                <div>
                  <div className="text-[10px] text-[#788596]">APOGEE</div>
                  <div className="text-[#83C8E8]">
                    {simulationResult ? `${simulationResult.summary.apogee_km} km` : "-- km"}
                  </div>
                </div>
                <div>
                  <div className="text-[10px] text-[#788596]">MAX VEL</div>
                  <div className="text-[#83C8E8]">
                    {simulationResult
                      ? `${simulationResult.summary.max_velocity_m_s} m/s`
                      : "-- m/s"}
                  </div>
                </div>
                <div>
                  <div className="text-[10px] text-[#788596]">MAX MACH</div>
                  <div className="text-[#C8D0DA]">
                    {simulationResult ? simulationResult.summary.max_mach : "--"}
                  </div>
                </div>
                <div>
                  <div className="text-[10px] text-[#788596]">MAX Q</div>
                  <div className="text-[#C6A66B]">
                    {simulationResult
                      ? `${simulationResult.summary.max_dynamic_pressure_kpa} kPa`
                      : "-- kPa"}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </aside>
      </div>

      {/* Bottom Telemetry Strip */}
      <footer className="flex h-9 shrink-0 items-center justify-between border-t border-[#1E293B] bg-[#101827] px-4 font-mono text-[11px] text-[#788596]">
        <div className="flex items-center gap-5 overflow-x-auto">
          <span>
            GEO:{" "}
            {lastSample
              ? `${lastSample.lat_deg.toFixed(2)}°, ${lastSample.lon_deg.toFixed(2)}°, ${(lastSample.altitude_m / 1000).toFixed(1)} km`
              : "[--, --, --]"}
          </span>
          <span>VEL: {lastSample ? `${lastSample.speed_m_s.toFixed(1)} m/s` : "-- m/s"}</span>
          <span>
            ATT (R/P/Y):{" "}
            {lastSample
              ? `${lastSample.roll_deg.toFixed(1)}°, ${lastSample.pitch_deg.toFixed(1)}°, ${lastSample.yaw_deg.toFixed(1)}°`
              : "[--°, --°, --°]"}
          </span>
          <span>
            THRUST: {lastSample ? `${(lastSample.thrust_n / 1000).toFixed(1)} kN` : "-- kN"}
          </span>
          <span>
            DYN PRESS:{" "}
            {lastSample
              ? `${(lastSample.dynamic_pressure_pa / 1000).toFixed(2)} kPa`
              : "-- kPa"}
          </span>
        </div>
        <div className="hidden items-center gap-2 sm:flex">
          <Database className="h-3.5 w-3.5 text-[#4FA7B5]" />
          <span>DB: {health?.database.backend?.toUpperCase() ?? "UNKNOWN"}</span>
        </div>
      </footer>
    </div>
  );
};
