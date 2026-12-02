import React, { useEffect, useRef, useState } from "react";
import * as Cesium from "cesium";
import { useMissionStore } from "../stores/useMissionStore";
import type { CameraPreset } from "../types/vyomastra";
import { Globe, MapPin, Navigation, Orbit, Rocket } from "lucide-react";

const CAMERA_PRESETS: { id: CameraPreset; label: string; icon: React.ReactNode }[] = [
  { id: "GLOBAL", label: "Global View", icon: <Globe className="h-3.5 w-3.5" /> },
  { id: "LAUNCH_SITE", label: "Launch Site", icon: <MapPin className="h-3.5 w-3.5" /> },
  { id: "ROCKET_TRACKING", label: "Rocket Tracking", icon: <Rocket className="h-3.5 w-3.5" /> },
  { id: "FLIGHT", label: "Flight View", icon: <Navigation className="h-3.5 w-3.5" /> },
  { id: "ORBITAL", label: "Orbital View", icon: <Orbit className="h-3.5 w-3.5" /> },
];

export const EarthViewport: React.FC = () => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const viewerRef = useRef<Cesium.Viewer | null>(null);
  const [viewerReady, setViewerReady] = useState(false);
  const [cesiumError, setCesiumError] = useState<string | null>(null);

  const selectedLaunchSite = useMissionStore((s) => s.selectedLaunchSite);
  const cameraPreset = useMissionStore((s) => s.cameraPreset);
  const setCameraPreset = useMissionStore((s) => s.setCameraPreset);

  const ionToken = import.meta.env.VITE_CESIUM_ION_TOKEN as string | undefined;

  useEffect(() => {
    if (!containerRef.current) return;

    try {
      if (ionToken) {
        Cesium.Ion.defaultAccessToken = ionToken;
      }

      const viewer = new Cesium.Viewer(containerRef.current, {
        animation: false,
        timeline: false,
        baseLayerPicker: false,
        geocoder: false,
        homeButton: false,
        sceneModePicker: false,
        navigationHelpButton: false,
        fullscreenButton: false,
        infoBox: false,
        selectionIndicator: false,
        creditContainer: document.createElement("div"),
        baseLayer: ionToken
          ? undefined
          : new Cesium.ImageryLayer(
              new Cesium.OpenStreetMapImageryProvider({
                url: "https://tile.openstreetmap.org/",
              })
            ),
      });

      viewer.scene.globe.enableLighting = true;
      viewer.scene.backgroundColor = Cesium.Color.fromCssColorString("#080B12");
      if (viewer.scene.skyAtmosphere) {
        viewer.scene.skyAtmosphere.show = true;
      }

      viewerRef.current = viewer;
      setViewerReady(true);

      return () => {
        if (!viewer.isDestroyed()) {
          viewer.destroy();
        }
        viewerRef.current = null;
      };
    } catch (err) {
      setCesiumError(err instanceof Error ? err.message : "Failed to initialize CesiumJS");
    }
  }, [ionToken]);

  // Update launch-site marker and camera when site or preset changes
  useEffect(() => {
    const viewer = viewerRef.current;
    if (!viewer || viewer.isDestroyed() || !viewerReady) return;

    viewer.entities.removeAll();
    const { latitude_deg, longitude_deg, altitude_m, name } = selectedLaunchSite;

    viewer.entities.add({
      name,
      position: Cesium.Cartesian3.fromDegrees(longitude_deg, latitude_deg, altitude_m),
      point: {
        pixelSize: 10,
        color: Cesium.Color.fromCssColorString("#C6A66B"),
        outlineColor: Cesium.Color.fromCssColorString("#080B12"),
        outlineWidth: 2,
      },
      label: {
        text: name,
        font: "12px JetBrains Mono, monospace",
        fillColor: Cesium.Color.fromCssColorString("#C8D0DA"),
        outlineColor: Cesium.Color.fromCssColorString("#080B12"),
        outlineWidth: 3,
        style: Cesium.LabelStyle.FILL_AND_OUTLINE,
        pixelOffset: new Cesium.Cartesian2(0, -18),
      },
    });

    const targetHeight =
      cameraPreset === "LAUNCH_SITE"
        ? 45000
        : cameraPreset === "ROCKET_TRACKING" || cameraPreset === "FLIGHT"
          ? 250000
          : cameraPreset === "ORBITAL"
            ? 8500000
            : 16000000;

    viewer.camera.flyTo({
      destination: Cesium.Cartesian3.fromDegrees(longitude_deg, latitude_deg, targetHeight),
      duration: 1.1,
    });
  }, [selectedLaunchSite, cameraPreset, viewerReady]);

  return (
    <div className="relative h-full w-full overflow-hidden rounded-lg border border-[#1E293B] bg-[#080B12]">
      {cesiumError ? (
        <div className="flex h-full flex-col items-center justify-center p-6 text-center">
          <p className="font-mono text-sm text-[#D76C70]">3D VIEWPORT INITIALIZATION ERROR</p>
          <p className="mt-2 max-w-md text-xs text-[#788596]">{cesiumError}</p>
        </div>
      ) : (
        <div ref={containerRef} className="h-full w-full" />
      )}

      {/* Top-left overlay: Engine & Imagery status */}
      <div className="pointer-events-none absolute top-3 left-3 flex flex-col gap-1.5">
        <div className="rounded border border-[#1E293B] bg-[#080B12]/85 px-3 py-1.5 backdrop-blur-sm">
          <div className="flex items-center gap-2 font-mono text-[11px]">
            <span className="h-2 w-2 rounded-full bg-[#E5A94D]" />
            <span className="text-[#E5A94D]">SIMULATION ENGINE: NOT INITIALISED</span>
          </div>
          <div className="mt-0.5 font-mono text-[10px] text-[#788596]">
            {ionToken
              ? "CESIUM ION: CONFIGURED"
              : "CESIUM ION: NOT CONNECTED (OPENSTREETMAP FALLBACK)"}
          </div>
        </div>
      </div>

      {/* Bottom-left overlay: Camera presets */}
      <div className="absolute bottom-3 left-3 flex flex-wrap gap-1.5">
        {CAMERA_PRESETS.map((preset) => {
          const active = cameraPreset === preset.id;
          return (
            <button
              key={preset.id}
              type="button"
              onClick={() => setCameraPreset(preset.id)}
              className={`inline-flex items-center gap-1.5 rounded border px-2.5 py-1 font-mono text-[11px] transition-colors ${
                active
                  ? "border-[#4FA7B5] bg-[#4FA7B5]/20 text-[#83C8E8]"
                  : "border-[#1E293B] bg-[#101827]/90 text-[#788596] hover:border-[#334155] hover:text-[#C8D0DA]"
              }`}
            >
              {preset.icon}
              {preset.label}
            </button>
          );
        })}
      </div>

      {/* Top-right overlay: Launch site coordinates */}
      <div className="pointer-events-none absolute top-3 right-3 rounded border border-[#1E293B] bg-[#080B12]/85 px-3 py-1.5 font-mono text-[11px]">
        <div className="text-[#C6A66B]">{selectedLaunchSite.name}</div>
        <div className="mt-0.5 text-[#788596]">
          LAT {selectedLaunchSite.latitude_deg.toFixed(4)}° | LON{" "}
          {selectedLaunchSite.longitude_deg.toFixed(4)}° | ALT {selectedLaunchSite.altitude_m} m
        </div>
      </div>
    </div>
  );
};
