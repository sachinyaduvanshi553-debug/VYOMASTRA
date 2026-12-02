import React from "react";
import { useMissionStore } from "../stores/useMissionStore";
import { AlertTriangle, CheckCircle2 } from "lucide-react";

export const VehicleConfigPage: React.FC = () => {
  const vehicles = useMissionStore((s) => s.vehicles);

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-base font-semibold tracking-wide text-[#C8D0DA]">
          VEHICLE &amp; PROPULSION CONFIGURATION
        </h1>
        <p className="text-xs text-[#788596]">
          Documented educational vehicle presets. Proprietary parameters are explicitly marked unavailable.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
        {vehicles.map((v) => (
          <div
            key={v.id}
            className="rounded-lg border border-[#1E293B] bg-[#101827] p-4"
          >
            <div className="flex items-start justify-between gap-2">
              <div>
                <h2 className="text-sm font-semibold text-[#C8D0DA]">{v.name}</h2>
                <div className="font-mono text-[11px] text-[#788596]">
                  {v.manufacturer} · {v.num_stages} Stages · {v.category}
                </div>
              </div>
              {v.is_complete_6dof_model ? (
                <span className="inline-flex items-center gap-1 rounded border border-[#78B99A]/40 bg-[#78B99A]/10 px-2 py-0.5 font-mono text-[10px] text-[#78B99A]">
                  <CheckCircle2 className="h-3 w-3" /> 6-DOF READY
                </span>
              ) : (
                <span className="inline-flex items-center gap-1 rounded border border-[#E5A94D]/40 bg-[#E5A94D]/10 px-2 py-0.5 font-mono text-[10px] text-[#E5A94D]">
                  <AlertTriangle className="h-3 w-3" /> PARTIAL PRESET
                </span>
              )}
            </div>

            <div className="mt-3 grid grid-cols-3 gap-2 rounded border border-[#1E293B] bg-[#080B12] p-2.5 font-mono text-xs">
              <div>
                <div className="text-[10px] text-[#788596]">LENGTH</div>
                <div className="text-[#C8D0DA]">{v.length_m ? `${v.length_m} m` : "N/A"}</div>
              </div>
              <div>
                <div className="text-[10px] text-[#788596]">DIAMETER</div>
                <div className="text-[#C8D0DA]">{v.diameter_m ? `${v.diameter_m} m` : "N/A"}</div>
              </div>
              <div>
                <div className="text-[10px] text-[#788596]">LEO PAYLOAD</div>
                <div className="text-[#83C8E8]">
                  {v.max_payload_leo_kg ? `${v.max_payload_leo_kg} kg` : "N/A"}
                </div>
              </div>
            </div>

            {v.missing_data_explanation && (
              <div className="mt-3 rounded border border-[#E5A94D]/30 bg-[#E5A94D]/5 p-2.5 text-xs text-[#C8D0DA]">
                <div className="font-mono text-[10px] text-[#E5A94D] uppercase">
                  Unavailable Parameters: {v.unavailable_parameters.join(", ")}
                </div>
                <p className="mt-1 text-[#788596]">{v.missing_data_explanation}</p>
              </div>
            )}

            <div className="mt-2 font-mono text-[10px] text-[#788596]">
              Source: {v.data_source}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
