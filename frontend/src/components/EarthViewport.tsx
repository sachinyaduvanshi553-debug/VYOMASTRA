import React, { useEffect, useMemo, useRef, useState } from "react";
import * as Cesium from "cesium";
import { useMissionStore } from "../stores/useMissionStore";
import type { CameraPreset, TrajectorySample } from "../types/vyomastra";
import {
  bodyToEciQuatToBodyToEcef,
  eciToEcefVec3,
  lerpVec3,
  rotateVecByQuat,
  slerpQuat,
} from "../utils/attitudeSync";
import {
  Camera,
  Eye,
  Flame,
  Globe,
  MapPin,
  Orbit,
  Pause,
  Play,
  Rocket,
  RotateCcw,
} from "lucide-react";

const CAMERA_PRESETS: { id: CameraPreset; label: string; icon: React.ReactNode }[] = [
  { id: "GLOBAL", label: "Global", icon: <Globe className="h-3.5 w-3.5" /> },
  { id: "LAUNCH_SITE", label: "Launch Site", icon: <MapPin className="h-3.5 w-3.5" /> },
  { id: "ROCKET_CHASE", label: "Rocket Chase", icon: <Rocket className="h-3.5 w-3.5" /> },
  { id: "SIDE_VIEW", label: "Side View", icon: <Eye className="h-3.5 w-3.5" /> },
  { id: "ORBITAL", label: "Orbital", icon: <Orbit className="h-3.5 w-3.5" /> },
  { id: "FREE_CAMERA", label: "Free Cam", icon: <Camera className="h-3.5 w-3.5" /> },
];

const PLAYBACK_SPEEDS = [0.25, 0.5, 1, 2, 5, 10];

interface InterpolatedFrame {
  tS: number;
  positionEcef: Cesium.Cartesian3;
  orientationEcef: Cesium.Quaternion;
  plumePositionEcef: Cesium.Cartesian3;
  nearestSample: TrajectorySample;
  isInterpolated: boolean;
}

function interpolateSimulationFrame(
  samples: TrajectorySample[],
  targetTimeS: number
): InterpolatedFrame | null {
  if (samples.length === 0) return null;
  if (samples.length === 1 || targetTimeS <= samples[0].t_s) {
    const s0 = samples[0];
    const pos = s0.r_eci_m
      ? eciToEcefVec3({ x: s0.r_eci_m[0], y: s0.r_eci_m[1], z: s0.r_eci_m[2] }, s0.t_s)
      : Cesium.Cartesian3.fromDegrees(s0.lon_deg, s0.lat_deg, Math.max(0, s0.altitude_m));
    const pCart =
      pos instanceof Cesium.Cartesian3 ? pos : new Cesium.Cartesian3(pos.x, pos.y, pos.z);
    const qEcef = s0.q_body_to_eci
      ? bodyToEciQuatToBodyToEcef(s0.q_body_to_eci, s0.t_s)
      : { w: 1, x: 0, y: 0, z: 0 };
    const aftOffset = rotateVecByQuat(qEcef, { x: -16.0, y: 0, z: 0 });
    return {
      tS: s0.t_s,
      positionEcef: pCart,
      orientationEcef: new Cesium.Quaternion(qEcef.x, qEcef.y, qEcef.z, qEcef.w),
      plumePositionEcef: new Cesium.Cartesian3(
        pCart.x + aftOffset.x,
        pCart.y + aftOffset.y,
        pCart.z + aftOffset.z
      ),
      nearestSample: s0,
      isInterpolated: false,
    };
  }

  let i = samples.findIndex((s) => s.t_s >= targetTimeS);
  if (i === -1) i = samples.length - 1;
  if (i === 0) i = 1;

  const s0 = samples[i - 1];
  const s1 = samples[i];
  const dt = s1.t_s - s0.t_s;
  const alpha = dt > 1e-6 ? Math.max(0, Math.min(1, (targetTimeS - s0.t_s) / dt)) : 0;

  let pCart: Cesium.Cartesian3;
  if (s0.r_eci_m && s1.r_eci_m) {
    const p0 = eciToEcefVec3({ x: s0.r_eci_m[0], y: s0.r_eci_m[1], z: s0.r_eci_m[2] }, s0.t_s);
    const p1 = eciToEcefVec3({ x: s1.r_eci_m[0], y: s1.r_eci_m[1], z: s1.r_eci_m[2] }, s1.t_s);
    const pInterp = lerpVec3(p0, p1, alpha);
    pCart = new Cesium.Cartesian3(pInterp.x, pInterp.y, pInterp.z);
  } else {
    const lon = s0.lon_deg + alpha * (s1.lon_deg - s0.lon_deg);
    const lat = s0.lat_deg + alpha * (s1.lat_deg - s0.lat_deg);
    const alt = Math.max(0, s0.altitude_m + alpha * (s1.altitude_m - s0.altitude_m));
    pCart = Cesium.Cartesian3.fromDegrees(lon, lat, alt);
  }

  const q0 = s0.q_body_to_eci
    ? bodyToEciQuatToBodyToEcef(s0.q_body_to_eci, s0.t_s)
    : { w: 1, x: 0, y: 0, z: 0 };
  const q1 = s1.q_body_to_eci
    ? bodyToEciQuatToBodyToEcef(s1.q_body_to_eci, s1.t_s)
    : q0;
  const qInterp = slerpQuat(q0, q1, alpha);

  const aftOffset = rotateVecByQuat(qInterp, { x: -16.0, y: 0, z: 0 });
  const nearest = alpha < 0.5 ? s0 : s1;

  return {
    tS: targetTimeS,
    positionEcef: pCart,
    orientationEcef: new Cesium.Quaternion(qInterp.x, qInterp.y, qInterp.z, qInterp.w),
    plumePositionEcef: new Cesium.Cartesian3(
      pCart.x + aftOffset.x,
      pCart.y + aftOffset.y,
      pCart.z + aftOffset.z
    ),
    nearestSample: nearest,
    isInterpolated: alpha > 0.01 && alpha < 0.99,
  };
}

export const EarthViewport: React.FC = () => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const viewerRef = useRef<Cesium.Viewer | null>(null);
  const rocketEntityRef = useRef<Cesium.Entity | null>(null);
  const plumeEntityRef = useRef<Cesium.Entity | null>(null);

  const [viewerReady, setViewerReady] = useState(false);
  const [cesiumError, setCesiumError] = useState<string | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [playbackSpeed, setPlaybackSpeed] = useState(1);
  const [playbackTimeS, setPlaybackTimeS] = useState(0);

  const selectedLaunchSite = useMissionStore((s) => s.selectedLaunchSite);
  const cameraPreset = useMissionStore((s) => s.cameraPreset);
  const setCameraPreset = useMissionStore((s) => s.setCameraPreset);
  const simulationResult = useMissionStore((s) => s.simulationResult);
  const simulationDetails = useMissionStore((s) => s.simulationDetails);
  const setSelectedSampleIndex = useMissionStore((s) => s.setSelectedSampleIndex);

  const ionToken = import.meta.env.VITE_CESIUM_ION_TOKEN as string | undefined;
  const samples = simulationResult?.samples ?? [];
  const totalDurationS = samples.length > 0 ? samples[samples.length - 1].t_s : 0;

  // Reset playback clock when a new simulation finishes
  useEffect(() => {
    setIsPlaying(false);
    setPlaybackTimeS(0);
  }, [simulationDetails?.simulation_id]);

  // Animation loop driven strictly by simulation timestamps (throttled ~20 Hz)
  useEffect(() => {
    if (!isPlaying || samples.length < 2) return;
    let lastWall = performance.now();
    let rafId = 0;

    const tick = (now: number) => {
      const dtWall = (now - lastWall) / 1000.0;
      if (dtWall >= 0.045) {
        lastWall = now;
        setPlaybackTimeS((prev) => {
          const next = prev + dtWall * playbackSpeed;
          if (next >= totalDurationS) {
            setIsPlaying(false);
            return totalDurationS;
          }
          return next;
        });
      }
      rafId = requestAnimationFrame(tick);
    };

    rafId = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(rafId);
  }, [isPlaying, playbackSpeed, samples.length, totalDurationS]);

  // Sync store index for bottom bar
  useEffect(() => {
    if (samples.length === 0) return;
    const idx = samples.findIndex((s) => s.t_s >= playbackTimeS);
    setSelectedSampleIndex(idx === -1 ? samples.length - 1 : idx);
  }, [playbackTimeS, samples, setSelectedSampleIndex]);

  const currentFrame = useMemo(
    () => interpolateSimulationFrame(samples, playbackTimeS),
    [samples, playbackTimeS]
  );

  // Initialize Cesium Viewer once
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
        rocketEntityRef.current = null;
        plumeEntityRef.current = null;
      };
    } catch (err) {
      setCesiumError(err instanceof Error ? err.message : "Failed to initialize CesiumJS");
    }
  }, [ionToken]);

  // Rebuild static launch site + trajectory polyline + rocket/plume entities when simulation changes
  useEffect(() => {
    const viewer = viewerRef.current;
    if (!viewer || viewer.isDestroyed() || !viewerReady) return;

    viewer.entities.removeAll();
    rocketEntityRef.current = null;
    plumeEntityRef.current = null;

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

    if (samples.length > 1) {
      const positions: Cesium.Cartesian3[] = [];
      let apogeeSample = samples[0];
      for (const s of samples) {
        if (s.r_eci_m) {
          const ecef = eciToEcefVec3(
            { x: s.r_eci_m[0], y: s.r_eci_m[1], z: s.r_eci_m[2] },
            s.t_s
          );
          positions.push(new Cesium.Cartesian3(ecef.x, ecef.y, ecef.z));
        } else {
          positions.push(
            Cesium.Cartesian3.fromDegrees(s.lon_deg, s.lat_deg, Math.max(0, s.altitude_m))
          );
        }
        if (s.altitude_m > apogeeSample.altitude_m) apogeeSample = s;
      }

      viewer.entities.add({
        name: "6-DOF Simulated Trajectory",
        polyline: {
          positions,
          width: 3,
          material: Cesium.Color.fromCssColorString("#83C8E8"),
        },
      });

      viewer.entities.add({
        name: "Simulated Apogee",
        position: Cesium.Cartesian3.fromDegrees(
          apogeeSample.lon_deg,
          apogeeSample.lat_deg,
          Math.max(0, apogeeSample.altitude_m)
        ),
        point: {
          pixelSize: 8,
          color: Cesium.Color.fromCssColorString("#78B99A"),
          outlineColor: Cesium.Color.fromCssColorString("#080B12"),
          outlineWidth: 2,
        },
        label: {
          text: `APOGEE ${simulationResult!.summary.apogee_km.toFixed(1)} km`,
          font: "11px JetBrains Mono, monospace",
          fillColor: Cesium.Color.fromCssColorString("#78B99A"),
          outlineColor: Cesium.Color.fromCssColorString("#080B12"),
          outlineWidth: 3,
          style: Cesium.LabelStyle.FILL_AND_OUTLINE,
          pixelOffset: new Cesium.Cartesian2(0, -16),
        },
      });

      const initialFrame = interpolateSimulationFrame(samples, 0);
      if (initialFrame) {
        rocketEntityRef.current = viewer.entities.add({
          name: "VYM-EDU-1 3D Vehicle",
          position: initialFrame.positionEcef,
          orientation: initialFrame.orientationEcef,
          model: {
            uri: "/models/rocket/rocket.glb",
            minimumPixelSize: 64,
            maximumScale: 15000,
          },
        });

        plumeEntityRef.current = viewer.entities.add({
          name: "Educational Engine Plume",
          position: initialFrame.plumePositionEcef,
          orientation: initialFrame.orientationEcef,
          show: initialFrame.nearestSample.thrust_n > 0,
          cylinder: {
            length: 14.0,
            topRadius: 0.1,
            bottomRadius: 1.2,
            material: Cesium.Color.fromCssColorString("#E5A94D").withAlpha(0.75),
          },
        });
      }
    }
  }, [selectedLaunchSite, samples, simulationResult, viewerReady]);

  // Update rocket position/orientation/plume on playback tick
  useEffect(() => {
    const viewer = viewerRef.current;
    if (!viewer || viewer.isDestroyed() || !currentFrame) return;

    if (rocketEntityRef.current) {
      rocketEntityRef.current.position = new Cesium.ConstantPositionProperty(
        currentFrame.positionEcef
      );
      rocketEntityRef.current.orientation = new Cesium.ConstantProperty(
        currentFrame.orientationEcef
      );
    }

    if (plumeEntityRef.current) {
      const activeThrust = currentFrame.nearestSample.thrust_n > 0;
      plumeEntityRef.current.show = activeThrust;
      if (activeThrust) {
        plumeEntityRef.current.position = new Cesium.ConstantPositionProperty(
          currentFrame.plumePositionEcef
        );
        plumeEntityRef.current.orientation = new Cesium.ConstantProperty(
          currentFrame.orientationEcef
        );
      }
    }

    if (
      (cameraPreset === "ROCKET_CHASE" || cameraPreset === "SIDE_VIEW") &&
      rocketEntityRef.current
    ) {
      const offset =
        cameraPreset === "ROCKET_CHASE"
          ? new Cesium.HeadingPitchRange(0.0, -0.35, 1800)
          : new Cesium.HeadingPitchRange(Math.PI / 2, -0.1, 2500);
      viewer.camera.lookAt(currentFrame.positionEcef, offset);
    }
  }, [currentFrame, cameraPreset]);

  // Handle explicit camera preset switches (without resetting playback time)
  useEffect(() => {
    const viewer = viewerRef.current;
    if (!viewer || viewer.isDestroyed() || !viewerReady) return;

    if (cameraPreset === "FREE_CAMERA") {
      viewer.camera.lookAtTransform(Cesium.Matrix4.IDENTITY);
      return;
    }

    if (
      (cameraPreset === "ROCKET_CHASE" || cameraPreset === "SIDE_VIEW") &&
      currentFrame
    ) {
      return; // handled smoothly by tracking effect
    }

    viewer.camera.lookAtTransform(Cesium.Matrix4.IDENTITY);
    const { latitude_deg, longitude_deg } = selectedLaunchSite;
    const height =
      cameraPreset === "LAUNCH_SITE"
        ? 35000
        : cameraPreset === "ORBITAL"
          ? 7500000
          : 15000000;

    viewer.camera.flyTo({
      destination: Cesium.Cartesian3.fromDegrees(longitude_deg, latitude_deg, height),
      duration: 0.9,
    });
  }, [cameraPreset, selectedLaunchSite, viewerReady]);

  const ns = currentFrame?.nearestSample ?? null;
  const accelMag =
    ns?.a_eci_m_s2 && ns.a_eci_m_s2.length === 3
      ? Math.hypot(ns.a_eci_m_s2[0], ns.a_eci_m_s2[1], ns.a_eci_m_s2[2])
      : null;
  const omegaMag =
    ns?.omega_body_rad_s && ns.omega_body_rad_s.length === 3
      ? Math.hypot(ns.omega_body_rad_s[0], ns.omega_body_rad_s[1], ns.omega_body_rad_s[2])
      : null;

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

      {/* Top-left overlay: Engine status & Mission Telemetry Overlay */}
      <div className="pointer-events-none absolute top-3 left-3 flex flex-col gap-2">
        <div className="rounded border border-[#1E293B] bg-[#080B12]/85 px-3 py-1.5 backdrop-blur-sm">
          <div className="flex items-center gap-2 font-mono text-[11px]">
            <span
              className={`h-2 w-2 rounded-full ${
                simulationResult ? "bg-[#78B99A]" : "bg-[#4FA7B5]"
              }`}
            />
            <span className={simulationResult ? "text-[#78B99A]" : "text-[#83C8E8]"}>
              {simulationResult
                ? `PHYSICS_SIMULATED (${simulationResult.integrator} · APOGEE ${simulationResult.summary.apogee_km} km)`
                : "6-DOF PHYSICS ENGINE: READY"}
            </span>
          </div>
          <div className="mt-0.5 font-mono text-[10px] text-[#788596]">
            {ionToken
              ? "CESIUM ION: CONFIGURED"
              : "CESIUM ION: NOT CONNECTED (OPENSTREETMAP FALLBACK)"}
          </div>
        </div>

        {ns && (
          <div className="w-72 rounded border border-[#1E293B] bg-[#080B12]/90 p-2.5 font-mono text-[10px] backdrop-blur-sm">
            <div className="flex items-center justify-between text-[#C6A66B]">
              <span>
                T+{playbackTimeS.toFixed(1)}s {currentFrame?.isInterpolated ? "(INTERP)" : ""}
              </span>
              <span className="flex items-center gap-1 text-[#83C8E8]">
                {ns.thrust_n > 0 && <Flame className="h-3 w-3 text-[#E5A94D]" />}
                {ns.flight_phase}
              </span>
            </div>
            <div className="mt-1.5 grid grid-cols-2 gap-x-3 gap-y-1 text-[#C8D0DA]">
              <span>ALT: {(ns.altitude_m / 1000).toFixed(2)} km</span>
              <span>VEL: {ns.speed_m_s.toFixed(1)} m/s</span>
              <span>ACC: {accelMag != null ? `${accelMag.toFixed(2)} m/s²` : "--"}</span>
              <span>Q: {(ns.dynamic_pressure_pa / 1000).toFixed(2)} kPa</span>
              <span>MASS: {ns.mass_kg.toFixed(0)} kg</span>
              <span>PROP: {ns.propellant_remaining_kg.toFixed(0)} kg</span>
              <span>
                R/P/Y: {ns.roll_deg.toFixed(0)}°/{ns.pitch_deg.toFixed(0)}°/{ns.yaw_deg.toFixed(0)}°
              </span>
              <span>ω: {omegaMag != null ? `${omegaMag.toFixed(3)} rad/s` : "--"}</span>
            </div>
          </div>
        )}
      </div>

      {/* Top-right overlay: Launch site coordinates */}
      <div className="pointer-events-none absolute top-3 right-3 rounded border border-[#1E293B] bg-[#080B12]/85 px-3 py-1.5 font-mono text-[11px]">
        <div className="text-[#C6A66B]">{selectedLaunchSite.name}</div>
        <div className="mt-0.5 text-[#788596]">
          LAT {selectedLaunchSite.latitude_deg.toFixed(4)}° | LON{" "}
          {selectedLaunchSite.longitude_deg.toFixed(4)}° | ALT {selectedLaunchSite.altitude_m} m
        </div>
      </div>

      {/* Bottom overlay: Flight Playback Controls, Events & Camera Modes */}
      <div className="absolute right-3 bottom-3 left-3 flex flex-col gap-2">
        {samples.length > 1 && (
          <div className="flex flex-wrap items-center justify-between gap-2 rounded border border-[#1E293B] bg-[#080B12]/90 px-3 py-2 font-mono text-[11px]">
            <div className="flex items-center gap-1.5">
              <button
                type="button"
                onClick={() => {
                  if (playbackTimeS >= totalDurationS) setPlaybackTimeS(0);
                  setIsPlaying((p) => !p);
                }}
                className="inline-flex items-center gap-1 rounded border border-[#78B99A] bg-[#78B99A]/15 px-2 py-1 text-[#78B99A] hover:bg-[#78B99A]/25"
              >
                {isPlaying ? <Pause className="h-3 w-3" /> : <Play className="h-3 w-3" />}
                {isPlaying ? "PAUSE" : "PLAY"}
              </button>
              <button
                type="button"
                onClick={() => {
                  setIsPlaying(false);
                  setPlaybackTimeS(0);
                }}
                className="rounded border border-[#1E293B] bg-[#171F2C] p-1 text-[#788596] hover:text-[#C8D0DA]"
                title="Restart playback"
              >
                <RotateCcw className="h-3 w-3" />
              </button>
              <select
                value={playbackSpeed}
                onChange={(e) => setPlaybackSpeed(Number(e.target.value))}
                className="rounded border border-[#1E293B] bg-[#171F2C] px-1.5 py-1 text-[10px] text-[#83C8E8]"
              >
                {PLAYBACK_SPEEDS.map((sp) => (
                  <option key={sp} value={sp}>
                    {sp}x
                  </option>
                ))}
              </select>
            </div>

            <div className="flex flex-1 items-center gap-2 px-2">
              <input
                type="range"
                min={0}
                max={totalDurationS}
                step={0.1}
                value={playbackTimeS}
                onChange={(e) => {
                  setIsPlaying(false);
                  setPlaybackTimeS(Number(e.target.value));
                }}
                className="w-full min-w-[120px] accent-[#83C8E8]"
              />
              <span className="shrink-0 text-[#83C8E8]">
                {playbackTimeS.toFixed(1)} / {totalDurationS.toFixed(1)}s
              </span>
            </div>

            {/* Clickable backend event markers */}
            {simulationDetails && simulationDetails.events.length > 0 && (
              <div className="flex flex-wrap items-center gap-1">
                {simulationDetails.events.map((ev, idx) => (
                  <button
                    key={idx}
                    type="button"
                    onClick={() => {
                      setIsPlaying(false);
                      setPlaybackTimeS(Math.min(totalDurationS, ev.time_s));
                    }}
                    className="rounded border border-[#C6A66B]/40 bg-[#C6A66B]/10 px-1.5 py-0.5 text-[10px] text-[#C6A66B] hover:bg-[#C6A66B]/25"
                    title={ev.description}
                  >
                    {ev.event_type} @{ev.time_s}s
                  </button>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Camera Mode Buttons */}
        <div className="flex flex-wrap gap-1.5">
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
      </div>
    </div>
  );
};
