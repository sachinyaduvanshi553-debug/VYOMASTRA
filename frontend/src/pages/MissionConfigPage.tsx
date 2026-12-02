import React, { useState } from "react";
import { useMissionStore } from "../stores/useMissionStore";
import { Trash2, CheckCircle2 } from "lucide-react";

export const MissionConfigPage: React.FC = () => {
  const missions = useMissionStore((s) => s.missions);
  const vehicles = useMissionStore((s) => s.vehicles);
  const activeMissionId = useMissionStore((s) => s.activeMissionId);
  const selectedLaunchSite = useMissionStore((s) => s.selectedLaunchSite);
  const createMission = useMissionStore((s) => s.createMission);
  const deleteMission = useMissionStore((s) => s.deleteMission);
  const setActiveMissionId = useMissionStore((s) => s.setActiveMissionId);

  const [form, setForm] = useState({
    mission_identifier: `VYM-${String(missions.length + 1).padStart(3, "0")}`,
    name: "SDSC LEO Reference Mission",
    mission_type: "LEO",
    vehicle_name: vehicles[0]?.name ?? "PSLV (Reference Preset)",
    launch_site_name: selectedLaunchSite.name,
    latitude_deg: selectedLaunchSite.latitude_deg,
    longitude_deg: selectedLaunchSite.longitude_deg,
    launch_altitude_m: selectedLaunchSite.altitude_m,
    launch_azimuth_deg: 102.0,
    launch_datetime_utc: "2026-12-15T04:30:00Z",
    target_orbit_type: "LEO",
    target_altitude_km: 450,
    target_inclination_deg: 45,
    target_eccentricity: 0.0,
    payload_mass_kg: 1200,
    simulation_duration_s: 600,
    simulation_mode: "6-DOF" as "3-DOF" | "6-DOF",
    atmospheric_model: "US_STANDARD_1976",
    integrator: "RK45",
  });

  const [submitting, setSubmitting] = useState(false);
  const [feedback, setFeedback] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setFeedback(null);
    try {
      const matchedVehicle = vehicles.find((v) => v.name === form.vehicle_name);
      await createMission({
        ...form,
        vehicle_id: matchedVehicle?.id ?? null,
      });
      setFeedback("Mission configuration saved to backend database.");
    } catch (err) {
      setFeedback(err instanceof Error ? err.message : "Failed to save mission");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-base font-semibold tracking-wide text-[#C8D0DA]">
          MISSION CONFIGURATION
        </h1>
        <p className="text-xs text-[#788596]">
          Define reproducible mission parameters, launch coordinates, and target orbit.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
        <form
          onSubmit={handleSubmit}
          className="space-y-4 rounded-lg border border-[#1E293B] bg-[#101827] p-4 lg:col-span-2"
        >
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <label className="block text-xs">
              <span className="font-mono text-[#788596]">MISSION IDENTIFIER</span>
              <input
                type="text"
                required
                value={form.mission_identifier}
                onChange={(e) => setForm({ ...form, mission_identifier: e.target.value })}
                className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 font-mono text-xs text-[#C8D0DA]"
              />
            </label>
            <label className="block text-xs">
              <span className="font-mono text-[#788596]">MISSION NAME</span>
              <input
                type="text"
                required
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 text-xs text-[#C8D0DA]"
              />
            </label>
            <label className="block text-xs">
              <span className="font-mono text-[#788596]">MISSION TYPE</span>
              <select
                value={form.mission_type}
                onChange={(e) => setForm({ ...form, mission_type: e.target.value })}
                className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 text-xs text-[#C8D0DA]"
              >
                {["LEO", "SSO", "Polar orbit", "GTO", "GEO", "Lunar transfer", "Interplanetary", "Custom"].map(
                  (t) => (
                    <option key={t} value={t}>
                      {t}
                    </option>
                  )
                )}
              </select>
            </label>
            <label className="block text-xs">
              <span className="font-mono text-[#788596]">LAUNCH VEHICLE</span>
              <select
                value={form.vehicle_name}
                onChange={(e) => setForm({ ...form, vehicle_name: e.target.value })}
                className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 text-xs text-[#C8D0DA]"
              >
                {vehicles.map((v) => (
                  <option key={v.id} value={v.name}>
                    {v.name}
                  </option>
                ))}
              </select>
            </label>
            <label className="block text-xs">
              <span className="font-mono text-[#788596]">PAYLOAD MASS (kg)</span>
              <input
                type="number"
                min={1}
                step="any"
                required
                value={form.payload_mass_kg}
                onChange={(e) => setForm({ ...form, payload_mass_kg: Number(e.target.value) })}
                className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 font-mono text-xs text-[#C8D0DA]"
              />
            </label>
            <label className="block text-xs">
              <span className="font-mono text-[#788596]">TARGET ALTITUDE (km)</span>
              <input
                type="number"
                min={80}
                step="any"
                value={form.target_altitude_km}
                onChange={(e) => setForm({ ...form, target_altitude_km: Number(e.target.value) })}
                className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 font-mono text-xs text-[#C8D0DA]"
              />
            </label>
            <label className="block text-xs">
              <span className="font-mono text-[#788596]">SIMULATION MODE</span>
              <select
                value={form.simulation_mode}
                onChange={(e) =>
                  setForm({ ...form, simulation_mode: e.target.value as "3-DOF" | "6-DOF" })
                }
                className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 font-mono text-xs text-[#C8D0DA]"
              >
                <option value="6-DOF">6-DOF</option>
                <option value="3-DOF">3-DOF</option>
              </select>
            </label>
            <label className="block text-xs">
              <span className="font-mono text-[#788596]">DURATION (s)</span>
              <input
                type="number"
                min={10}
                value={form.simulation_duration_s}
                onChange={(e) =>
                  setForm({ ...form, simulation_duration_s: Number(e.target.value) })
                }
                className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 font-mono text-xs text-[#C8D0DA]"
              />
            </label>
          </div>

          {feedback && (
            <div className="rounded border border-[#4FA7B5]/40 bg-[#4FA7B5]/10 px-3 py-2 text-xs text-[#83C8E8]">
              {feedback}
            </div>
          )}

          <button
            type="submit"
            disabled={submitting}
            className="rounded border border-[#C6A66B] bg-[#C6A66B]/15 px-4 py-2 font-mono text-xs font-medium text-[#C6A66B] hover:bg-[#C6A66B]/25 disabled:opacity-50"
          >
            {submitting ? "SAVING..." : "SAVE MISSION CONFIGURATION"}
          </button>
        </form>

        {/* Saved Missions List */}
        <div className="rounded-lg border border-[#1E293B] bg-[#101827] p-4">
          <h2 className="mb-3 font-mono text-xs font-semibold tracking-wider text-[#C6A66B] uppercase">
            Saved Missions ({missions.length})
          </h2>
          {missions.length === 0 ? (
            <p className="text-xs text-[#788596]">No missions persisted yet.</p>
          ) : (
            <div className="space-y-2">
              {missions.map((m) => {
                const isActive = m.id === activeMissionId;
                return (
                  <div
                    key={m.id}
                    className={`rounded border p-2.5 text-xs ${
                      isActive
                        ? "border-[#4FA7B5] bg-[#171F2C]"
                        : "border-[#1E293B] bg-[#080B12]"
                    }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <button
                        type="button"
                        onClick={() => setActiveMissionId(m.id)}
                        className="text-left"
                      >
                        <div className="font-mono text-[11px] text-[#C6A66B]">
                          {m.mission_identifier}
                        </div>
                        <div className="font-medium text-[#C8D0DA]">{m.name}</div>
                        <div className="text-[11px] text-[#788596]">
                          {m.mission_type} · {m.vehicle_name}
                        </div>
                      </button>
                      <div className="flex items-center gap-1">
                        {isActive && <CheckCircle2 className="h-3.5 w-3.5 text-[#78B99A]" />}
                        <button
                          type="button"
                          onClick={() => deleteMission(m.id)}
                          className="p-1 text-[#788596] hover:text-[#D76C70]"
                          title="Delete mission"
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                        </button>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
