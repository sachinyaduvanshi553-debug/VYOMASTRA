import React from "react";
import { useMissionStore } from "../stores/useMissionStore";
import { MapPin, Check } from "lucide-react";

const KNOWN_LAUNCH_SITES = [
  {
    name: "Satish Dhawan Space Centre (SDSC), Sriharikota",
    country: "India",
    latitude_deg: 13.7199,
    longitude_deg: 80.2304,
    altitude_m: 10,
  },
  {
    name: "Cape Canaveral Space Force Station (LC-39A / SLC-40)",
    country: "United States",
    latitude_deg: 28.5618,
    longitude_deg: -80.5772,
    altitude_m: 3,
  },
  {
    name: "Guiana Space Centre (CSG), Kourou",
    country: "French Guiana",
    latitude_deg: 5.236,
    longitude_deg: -52.768,
    altitude_m: 14,
  },
  {
    name: "Vandenberg Space Force Base",
    country: "United States",
    latitude_deg: 34.742,
    longitude_deg: -120.5724,
    altitude_m: 112,
  },
  {
    name: "Rocket Lab Launch Complex 1, Mahia",
    country: "New Zealand",
    latitude_deg: -39.2615,
    longitude_deg: 177.8649,
    altitude_m: 104,
  },
];

export const LaunchSitePage: React.FC = () => {
  const selected = useMissionStore((s) => s.selectedLaunchSite);
  const setSelected = useMissionStore((s) => s.setSelectedLaunchSite);

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-base font-semibold tracking-wide text-[#C8D0DA]">
          LAUNCH SITE SELECTION
        </h1>
        <p className="text-xs text-[#788596]">
          Select a documented launch complex to update the 3D Earth marker and mission coordinates.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
        {KNOWN_LAUNCH_SITES.map((site) => {
          const isSelected = selected.name === site.name;
          return (
            <button
              key={site.name}
              type="button"
              onClick={() => setSelected(site)}
              className={`rounded-lg border p-4 text-left transition-colors ${
                isSelected
                  ? "border-[#C6A66B] bg-[#171F2C]"
                  : "border-[#1E293B] bg-[#101827] hover:border-[#334155]"
              }`}
            >
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-2">
                  <MapPin className="h-4 w-4 text-[#C6A66B]" />
                  <span className="text-sm font-medium text-[#C8D0DA]">{site.name}</span>
                </div>
                {isSelected && <Check className="h-4 w-4 text-[#78B99A]" />}
              </div>
              <div className="mt-2 font-mono text-xs text-[#788596]">
                {site.country} · LAT {site.latitude_deg.toFixed(4)}° · LON{" "}
                {site.longitude_deg.toFixed(4)}° · ALT {site.altitude_m} m
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
};
