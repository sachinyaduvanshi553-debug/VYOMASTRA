import React, { useState } from "react";
import { StatusBadge } from "../components/StatusBadge";
import { useMissionStore } from "../stores/useMissionStore";

export const WeatherIntelligencePage: React.FC = () => {
  const providers = useMissionStore((s) => s.environmentProviders);
  const activeProfile = useMissionStore((s) => s.activeAtmosphericProfile);
  const environmentError = useMissionStore((s) => s.environmentError);
  const selectedSite = useMissionStore((s) => s.selectedLaunchSite);
  const buildStandardProfile = useMissionStore((s) => s.buildStandardProfile);
  const uploadAtmosphericProfile = useMissionStore((s) => s.uploadAtmosphericProfile);
  const retrieveFromProvider = useMissionStore((s) => s.retrieveFromProvider);

  const [selectedProvider, setSelectedProvider] = useState<string>("us76");
  const [stationId, setStationId] = useState("INM00043279");

  const handleLoadProfile = async () => {
    if (selectedProvider === "us76") {
      await buildStandardProfile();
    } else if (selectedProvider === "user_uploaded") {
      // Sample validated educational profile with surface & upper wind shear
      await uploadAtmosphericProfile([
        { altitude_m: 0, temperature_k: 301.15, pressure_pa: 101100, wind_u_m_s: 4.5, wind_v_m_s: -2.0, quality_flag: "USER_VALID" },
        { altitude_m: 5000, temperature_k: 268.0, pressure_pa: 54500, wind_u_m_s: 12.0, wind_v_m_s: -4.5, quality_flag: "USER_VALID" },
        { altitude_m: 12000, temperature_k: 221.0, pressure_pa: 19800, wind_u_m_s: 28.0, wind_v_m_s: 6.0, quality_flag: "USER_VALID" },
        { altitude_m: 25000, temperature_k: 224.0, pressure_pa: 2540, wind_u_m_s: -10.0, wind_v_m_s: 3.0, quality_flag: "USER_VALID" },
      ]);
    } else if (selectedProvider === "era5" || selectedProvider === "noaa_gfs" || selectedProvider === "igra") {
      await retrieveFromProvider(selectedProvider, stationId);
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-base font-semibold tracking-wide text-[#C8D0DA]">
            ATMOSPHERIC &amp; WEATHER INTELLIGENCE
          </h1>
          <p className="text-xs text-[#788596]">
            Select US76 standard, ERA5 reanalysis, NOAA GFS forecast, IGRA radiosonde, or custom profiles.
          </p>
        </div>
        <StatusBadge
          status={activeProfile ? "ONLINE" : "NOT_CONNECTED"}
          label={activeProfile ? activeProfile.metadata.data_type : "NO ACTIVE PROFILE"}
        />
      </div>

      {/* Provider Status Cards */}
      <div className="grid grid-cols-1 gap-2.5 md:grid-cols-2 xl:grid-cols-3">
        {providers.map((p) => (
          <div
            key={p.provider_id}
            className={`rounded-lg border p-3 text-xs ${
              selectedProvider === p.provider_id
                ? "border-[#4FA7B5] bg-[#171F2C]"
                : "border-[#1E293B] bg-[#101827]"
            }`}
          >
            <div className="flex items-center justify-between gap-2">
              <span className="font-medium text-[#C8D0DA]">{p.name}</span>
              <StatusBadge
                status={p.configured ? "ONLINE" : "NOT_CONNECTED"}
                label={p.status}
              />
            </div>
            <div className="mt-1 font-mono text-[10px] text-[#C6A66B]">{p.data_type}</div>
            <p className="mt-1 text-[11px] text-[#788596]">{p.details}</p>
          </div>
        ))}
      </div>

      {/* Profile Loader Controls */}
      <div className="flex flex-wrap items-end gap-3 rounded-lg border border-[#1E293B] bg-[#101827] p-4">
        <label className="block text-xs">
          <span className="font-mono text-[#788596]">ATMOSPHERIC PROVIDER</span>
          <select
            value={selectedProvider}
            onChange={(e) => setSelectedProvider(e.target.value)}
            className="mt-1 rounded border border-[#1E293B] bg-[#080B12] px-3 py-1.5 font-mono text-xs text-[#C8D0DA]"
          >
            <option value="us76">US Standard Atmosphere 1976</option>
            <option value="era5">Copernicus ERA5 (Historical Reanalysis)</option>
            <option value="noaa_gfs">NOAA GFS (Numerical Weather Prediction)</option>
            <option value="igra">NOAA IGRA v2 (Radiosonde Observation)</option>
            <option value="user_uploaded">User Wind-Shear Reference Profile</option>
          </select>
        </label>

        {selectedProvider === "igra" && (
          <label className="block text-xs">
            <span className="font-mono text-[#788596]">IGRA STATION ID</span>
            <input
              type="text"
              value={stationId}
              onChange={(e) => setStationId(e.target.value)}
              className="mt-1 rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 font-mono text-xs text-[#C8D0DA]"
            />
          </label>
        )}

        <button
          type="button"
          onClick={handleLoadProfile}
          className="rounded border border-[#4FA7B5] bg-[#4FA7B5]/15 px-4 py-1.5 font-mono text-xs font-medium text-[#83C8E8] hover:bg-[#4FA7B5]/25"
        >
          LOAD PROFILE FOR {selectedSite.latitude_deg.toFixed(2)}°, {selectedSite.longitude_deg.toFixed(2)}°
        </button>
      </div>

      {environmentError && (
        <div className="rounded border border-[#D76C70]/40 bg-[#D76C70]/10 p-3 text-xs text-[#D76C70]">
          {environmentError}
        </div>
      )}

      {activeProfile && (
        <div className="space-y-3 rounded-lg border border-[#1E293B] bg-[#101827] p-4">
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
            <div>
              <div className="font-mono text-[#C6A66B]">{activeProfile.metadata.data_source}</div>
              <div className="text-[11px] text-[#788596]">
                Profile ID: {activeProfile.profile_id} · Timestamp: {activeProfile.metadata.timestamp_utc} ·
                Range: {activeProfile.min_altitude_m.toFixed(0)}–{activeProfile.max_altitude_m.toFixed(0)} m
                {activeProfile.metadata.station_distance_km != null &&
                  ` · Station Distance: ${activeProfile.metadata.station_distance_km} km`}
              </div>
            </div>
          </div>

          {activeProfile.metadata.warnings.map((w) => (
            <div key={w} className="rounded border border-[#E5A94D]/30 bg-[#E5A94D]/10 px-3 py-1.5 text-[11px] text-[#E5A94D]">
              {w}
            </div>
          ))}

          <div className="max-h-64 overflow-auto rounded border border-[#1E293B] bg-[#080B12]">
            <table className="w-full text-left font-mono text-[11px]">
              <thead className="sticky top-0 bg-[#171F2C] text-[#788596]">
                <tr>
                  <th className="px-3 py-2">ALT (m)</th>
                  <th className="px-3 py-2">TEMP (K)</th>
                  <th className="px-3 py-2">PRES (Pa)</th>
                  <th className="px-3 py-2">DENSITY (kg/m³)</th>
                  <th className="px-3 py-2">WIND U (m/s)</th>
                  <th className="px-3 py-2">WIND V (m/s)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1E293B]">
                {activeProfile.levels.map((lvl, i) => (
                  <tr key={i}>
                    <td className="px-3 py-1.5 text-[#C8D0DA]">{lvl.altitude_m.toFixed(0)}</td>
                    <td className="px-3 py-1.5 text-[#83C8E8]">{lvl.temperature_k?.toFixed(2) ?? "--"}</td>
                    <td className="px-3 py-1.5 text-[#C8D0DA]">{lvl.pressure_pa?.toFixed(1) ?? "--"}</td>
                    <td className="px-3 py-1.5 text-[#78B99A]">{lvl.density_kg_m3?.toExponential(3) ?? "--"}</td>
                    <td className="px-3 py-1.5 text-[#C6A66B]">{lvl.wind_u_m_s?.toFixed(2) ?? "--"}</td>
                    <td className="px-3 py-1.5 text-[#C6A66B]">{lvl.wind_v_m_s?.toFixed(2) ?? "--"}</td>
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
