import React, { useState } from "react";
import { Play, RotateCcw } from "lucide-react";
import { StatusBadge } from "../components/StatusBadge";
import { useMissionStore } from "../stores/useMissionStore";

export const SimulationPage: React.FC = () => {
  const vehicles = useMissionStore((s) => s.vehicles);
  const selectedLaunchSite = useMissionStore((s) => s.selectedLaunchSite);
  const activeAtmosphericProfile = useMissionStore((s) => s.activeAtmosphericProfile);
  const simulationResult = useMissionStore((s) => s.simulationResult);
  const simulationDetails = useMissionStore((s) => s.simulationDetails);
  const simulationValidation = useMissionStore((s) => s.simulationValidation);
  const simulating = useMissionStore((s) => s.simulating);
  const simulationError = useMissionStore((s) => s.simulationError);
  const runSimulation = useMissionStore((s) => s.runSimulation);
  const clearSimulation = useMissionStore((s) => s.clearSimulation);

  const defaultVehicle =
    vehicles.find((v) => v.is_complete_6dof_model)?.name ??
    "VYM-EDU-1 (Educational 6-DOF Reference)";

  const [vehicleName, setVehicleName] = useState(defaultVehicle);
  const [integrator, setIntegrator] = useState<"RK45" | "DOP853">("RK45");
  const [durationS, setDurationS] = useState(260);
  const [elevationDeg, setElevationDeg] = useState(86.0);
  const [azimuthDeg, setAzimuthDeg] = useState(102.0);
  const [payloadMassKg, setPayloadMassKg] = useState(150);
  const [sampleIntervalS, setSampleIntervalS] = useState<0.1 | 2>(2);

  const denseSampleCount = Math.floor(durationS / 0.1) + 1;
  const denseLimitExceeded = sampleIntervalS === 0.1 && denseSampleCount > 10000;

  const handleRun = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await runSimulation({
        vehicle_name: vehicleName,
        latitude_deg: selectedLaunchSite.latitude_deg,
        longitude_deg: selectedLaunchSite.longitude_deg,
        launch_altitude_m: selectedLaunchSite.altitude_m,
        launch_azimuth_deg: azimuthDeg,
        launch_elevation_deg: elevationDeg,
        payload_mass_kg: payloadMassKg,
        duration_s: durationS,
        integrator,
        sample_dt_s: sampleIntervalS,
        include_j2: true,
        environment_profile_id: activeAtmosphericProfile?.profile_id ?? null,
      });
    } catch {
      // handled in store simulationError
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-base font-semibold tracking-wide text-[#C8D0DA]">
            6-DOF SIMULATION WORKSPACE
          </h1>
          <p className="text-xs text-[#788596]">
            Authoritative rigid-body solver (ECI / ECEF / Body quaternions, US Standard 1976, J2 gravity).
          </p>
        </div>
        <StatusBadge
          status={simulationResult ? "ONLINE" : "ONLINE"}
          label={simulationResult ? "PHYSICS_SIMULATED" : "6-DOF ENGINE: READY"}
        />
      </div>

      <form
        onSubmit={handleRun}
        className="grid grid-cols-1 gap-3 rounded-lg border border-[#1E293B] bg-[#101827] p-4 sm:grid-cols-3 lg:grid-cols-6"
      >
        <label className="block text-xs sm:col-span-2">
          <span className="font-mono text-[#788596]">VEHICLE MODEL</span>
          <select
            value={vehicleName}
            onChange={(e) => setVehicleName(e.target.value)}
            className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 text-xs text-[#C8D0DA]"
          >
            {vehicles.map((v) => (
              <option key={v.id} value={v.name}>
                {v.name} {v.is_complete_6dof_model ? "(6-DOF READY)" : "(INCOMPLETE PRESET)"}
              </option>
            ))}
          </select>
        </label>

        <label className="block text-xs">
          <span className="font-mono text-[#788596]">INTEGRATOR</span>
          <select
            value={integrator}
            onChange={(e) => setIntegrator(e.target.value as "RK45" | "DOP853")}
            className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 font-mono text-xs text-[#C8D0DA]"
          >
            <option value="RK45">RK45</option>
            <option value="DOP853">DOP853</option>
          </select>
        </label>

        <label className="block text-xs">
          <span className="font-mono text-[#788596]">ELEVATION (Â°)</span>
          <input
            type="number"
            min={10}
            max={90}
            step="0.5"
            value={elevationDeg}
            onChange={(e) => setElevationDeg(Number(e.target.value))}
            className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 font-mono text-xs text-[#C8D0DA]"
          />
        </label>

        <label className="block text-xs">
          <span className="font-mono text-[#788596]">AZIMUTH (Â°)</span>
          <input
            type="number"
            min={0}
            max={360}
            step="1"
            value={azimuthDeg}
            onChange={(e) => setAzimuthDeg(Number(e.target.value))}
            className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 font-mono text-xs text-[#C8D0DA]"
          />
        </label>

        <label className="block text-xs">
          <span className="font-mono text-[#788596]">DURATION (s)</span>
          <input
            type="number"
            min={10}
            max={1800}
            value={durationS}
            onChange={(e) => setDurationS(Number(e.target.value))}
            className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 font-mono text-xs text-[#C8D0DA]"
          />
        </label>

        <div className="flex items-end gap-2 sm:col-span-3 lg:col-span-6">
          <label className="block w-40 text-xs">
            <span className="font-mono text-[#788596]">TELEMETRY SAMPLING</span>
            <select
              value={sampleIntervalS}
              onChange={(e) => setSampleIntervalS(Number(e.target.value) as 0.1 | 2)}
              className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 font-mono text-xs text-[#C8D0DA]"
            >
              <option value={2}>STANDARD · 2.0 s</option>
              <option value={0.1}>DENSE · 0.1 s</option>
            </select>
          </label>

          <label className="block w-36 text-xs">
            <span className="font-mono text-[#788596]">PAYLOAD (kg)</span>
            <input
              type="number"
              min={1}
              value={payloadMassKg}
              onChange={(e) => setPayloadMassKg(Number(e.target.value))}
              className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 font-mono text-xs text-[#C8D0DA]"
            />
          </label>
          {denseLimitExceeded && (
            <span className="text-[11px] text-[#D76C70]">
              Dense mode supports a maximum of 10,000 samples. Reduce duration below 999.9 seconds.
            </span>
          )}          <button
            type="submit"
            disabled={simulating || denseLimitExceeded}
            className="inline-flex items-center gap-1.5 rounded border border-[#78B99A] bg-[#78B99A]/15 px-4 py-1.5 font-mono text-xs font-medium text-[#78B99A] hover:bg-[#78B99A]/25 disabled:opacity-50"
          >
            <Play className="h-3.5 w-3.5" />
            {simulating ? "INTEGRATING..." : "RUN 6-DOF SIMULATION"}
          </button>
          <span className="font-mono text-[11px] text-[#788596]">
            ENV: {activeAtmosphericProfile ? activeAtmosphericProfile.metadata.provider : "US_STANDARD_1976"}
          </span>
          {simulationResult && (
            <button
              type="button"
              onClick={clearSimulation}
              className="inline-flex items-center gap-1.5 rounded border border-[#1E293B] bg-[#171F2C] px-3 py-1.5 font-mono text-xs text-[#788596] hover:text-[#C8D0DA]"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              CLEAR
            </button>
          )}
        </div>
      </form>

      {simulationError && (
        <div className="rounded border border-[#D76C70]/50 bg-[#D76C70]/10 p-3 text-xs text-[#D76C70]">
          {simulationError}
        </div>
      )}

      {simulationResult && (
        <div className="space-y-4">
          <div className="grid grid-cols-2 gap-3 md:grid-cols-5">
            <div className="rounded border border-[#1E293B] bg-[#101827] p-3">
              <div className="font-mono text-[10px] text-[#788596]">APOGEE</div>
              <div className="mt-1 font-mono text-lg font-semibold text-[#83C8E8]">
                {simulationResult.summary.apogee_km} km
              </div>
            </div>
            <div className="rounded border border-[#1E293B] bg-[#101827] p-3">
              <div className="font-mono text-[10px] text-[#788596]">MAX VELOCITY</div>
              <div className="mt-1 font-mono text-lg font-semibold text-[#83C8E8]">
                {simulationResult.summary.max_velocity_m_s} m/s
              </div>
            </div>
            <div className="rounded border border-[#1E293B] bg-[#101827] p-3">
              <div className="font-mono text-[10px] text-[#788596]">MAX MACH</div>
              <div className="mt-1 font-mono text-lg font-semibold text-[#C6A66B]">
                {simulationResult.summary.max_mach}
              </div>
            </div>
            <div className="rounded border border-[#1E293B] bg-[#101827] p-3">
              <div className="font-mono text-[10px] text-[#788596]">MAX Q</div>
              <div className="mt-1 font-mono text-lg font-semibold text-[#E5A94D]">
                {simulationResult.summary.max_dynamic_pressure_kpa} kPa
              </div>
            </div>
            <div className="rounded border border-[#1E293B] bg-[#101827] p-3">
              <div className="font-mono text-[10px] text-[#788596]">SAMPLES</div>
              <div className="mt-1 font-mono text-lg font-semibold text-[#78B99A]">
                {simulationResult.summary.sample_count}
              </div>
            </div>
          </div>

          {/* Warnings, Events & Numerical Validation */}
          {(simulationDetails || simulationValidation) && (
            <div className="grid grid-cols-1 gap-3 lg:grid-cols-2">
              {simulationDetails && (
                <div className="rounded-lg border border-[#1E293B] bg-[#101827] p-3 text-xs">
                  <div className="font-mono text-[10px] text-[#C6A66B] uppercase">
                    Simulation ID: {simulationDetails.simulation_id}
                  </div>
                  {simulationDetails.warnings.map((w) => (
                    <div key={w} className="mt-1.5 rounded border border-[#E5A94D]/30 bg-[#E5A94D]/10 px-2.5 py-1 text-[11px] text-[#E5A94D]">
                      {w}
                    </div>
                  ))}
                  <div className="mt-2 font-mono text-[10px] text-[#788596]">EVENTS ({simulationDetails.events.length})</div>
                  <div className="mt-1 space-y-1 font-mono text-[11px] text-[#C8D0DA]">
                    {simulationDetails.events.map((ev, i) => (
                      <div key={i}>
                        T+{ev.time_s}s Â· {ev.event_type}: {ev.description}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {simulationValidation && (
                <div className="rounded-lg border border-[#1E293B] bg-[#101827] p-3 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-[10px] text-[#C6A66B] uppercase">
                      Numerical Validation
                    </span>
                    <StatusBadge
                      status={simulationValidation.valid ? "ONLINE" : "UNAVAILABLE"}
                      label={simulationValidation.valid ? "VALIDATED" : "FAILED"}
                    />
                  </div>
                  <div className="mt-2 grid grid-cols-2 gap-1.5 font-mono text-[11px]">
                    {Object.entries(simulationValidation.checks).map(([k, ok]) => (
                      <div
                        key={k}
                        className={`rounded border px-2 py-1 ${
                          ok
                            ? "border-[#78B99A]/30 bg-[#78B99A]/10 text-[#78B99A]"
                            : "border-[#D76C70]/30 bg-[#D76C70]/10 text-[#D76C70]"
                        }`}
                      >
                        {k}: {ok ? "PASS" : "FAIL"}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          <div className="max-h-72 overflow-auto rounded-lg border border-[#1E293B] bg-[#101827]">
            <table className="w-full text-left font-mono text-[11px]">
              <thead className="sticky top-0 bg-[#171F2C] text-[#788596]">
                <tr>
                  <th className="px-3 py-2">T (s)</th>
                  <th className="px-3 py-2">PHASE</th>
                  <th className="px-3 py-2">ALT (km)</th>
                  <th className="px-3 py-2">VEL (m/s)</th>
                  <th className="px-3 py-2">MACH</th>
                  <th className="px-3 py-2">THRUST (kN)</th>
                  <th className="px-3 py-2">MASS (kg)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1E293B]">
                {simulationResult.samples.slice(0, 60).map((s) => (
                  <tr key={s.t_s} className="hover:bg-[#171F2C]/50">
                    <td className="px-3 py-1.5 text-[#C8D0DA]">{s.t_s.toFixed(1)}</td>
                    <td className="px-3 py-1.5 text-[#C6A66B]">{s.flight_phase}</td>
                    <td className="px-3 py-1.5 text-[#83C8E8]">{(s.altitude_m / 1000).toFixed(2)}</td>
                    <td className="px-3 py-1.5 text-[#83C8E8]">{s.speed_m_s.toFixed(1)}</td>
                    <td className="px-3 py-1.5 text-[#C8D0DA]">{s.mach.toFixed(2)}</td>
                    <td className="px-3 py-1.5 text-[#78B99A]">{(s.thrust_n / 1000).toFixed(1)}</td>
                    <td className="px-3 py-1.5 text-[#788596]">{s.mass_kg.toFixed(0)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};


