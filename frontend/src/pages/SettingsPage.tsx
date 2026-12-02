import React from "react";
import { useMissionStore } from "../stores/useMissionStore";
import { StatusBadge } from "../components/StatusBadge";

export const SettingsPage: React.FC = () => {
  const systemStatus = useMissionStore((s) => s.systemStatus);
  const health = useMissionStore((s) => s.health);

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-base font-semibold tracking-wide text-[#C8D0DA]">
          SYSTEM SETTINGS &amp; STATUS
        </h1>
        <p className="text-xs text-[#788596]">
          Live backend subsystem readiness and external API provider configuration status.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <div className="rounded-lg border border-[#1E293B] bg-[#101827] p-4">
          <h2 className="mb-3 font-mono text-xs font-semibold text-[#C6A66B] uppercase">
            Platform Subsystems
          </h2>
          <div className="space-y-2">
            {systemStatus?.subsystems.map((sub) => (
              <div
                key={sub.name}
                className="flex items-center justify-between rounded border border-[#1E293B] bg-[#080B12] px-3 py-2 text-xs"
              >
                <div>
                  <div className="font-medium text-[#C8D0DA]">{sub.name}</div>
                  <div className="text-[11px] text-[#788596]">{sub.message}</div>
                </div>
                <StatusBadge status={sub.status} />
              </div>
            )) ?? <div className="text-xs text-[#788596]">Loading subsystem status...</div>}
          </div>
        </div>

        <div className="space-y-4">
          <div className="rounded-lg border border-[#1E293B] bg-[#101827] p-4">
            <h2 className="mb-3 font-mono text-xs font-semibold text-[#C6A66B] uppercase">
              External Data Providers
            </h2>
            <div className="space-y-2">
              {systemStatus?.external_providers.map((prov) => (
                <div
                  key={prov.provider}
                  className="flex items-center justify-between rounded border border-[#1E293B] bg-[#080B12] px-3 py-2 text-xs"
                >
                  <div>
                    <div className="font-medium text-[#C8D0DA]">{prov.provider}</div>
                    <div className="font-mono text-[10px] text-[#788596]">{prov.category}</div>
                  </div>
                  <StatusBadge status={prov.status} />
                </div>
              ))}
            </div>
          </div>

          <div className="rounded-lg border border-[#1E293B] bg-[#101827] p-4 font-mono text-xs">
            <div className="text-[#C6A66B] uppercase">Database Connection</div>
            <div className="mt-1 text-[#788596]">
              Backend: {health?.database.backend ?? "unknown"} · Status:{" "}
              {health?.database.status ?? "unknown"}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
