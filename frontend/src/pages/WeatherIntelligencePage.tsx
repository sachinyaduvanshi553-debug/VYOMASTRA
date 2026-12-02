import React from "react";
import { StatusBadge } from "../components/StatusBadge";

export const WeatherIntelligencePage: React.FC = () => {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-base font-semibold tracking-wide text-[#C8D0DA]">
            WEATHER &amp; SATELLITE IMAGE INTELLIGENCE
          </h1>
          <p className="text-xs text-[#788596]">
            ERA5 reanalysis, NOAA GFS/IGRA, IMD, MOSDAC, and CloudSEN12 segmentation.
          </p>
        </div>
        <StatusBadge status="NOT_CONNECTED" label="DATA SOURCE: NOT CONNECTED" />
      </div>

      <div className="rounded-lg border border-[#1E293B] bg-[#101827] p-5 text-xs text-[#788596]">
        External weather and satellite imagery providers are not yet connected. Historical
        reanalysis, forecast data, and observations remain strictly separated once configured in
        Phase 4 &amp; Phase 10.
      </div>
    </div>
  );
};
