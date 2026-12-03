import { create } from "zustand";
import { api } from "../services/api";
import type {
  AtmosphericLevel,
  AtmosphericProfile,
  AtmosphericProviderInfo,
  CameraPreset,
  HealthResponse,
  Mission,
  MissionCreatePayload,
  SimulationResultsResponse,
  SimulationRunRequest,
  SimulationRunResponse,
  SimulationValidationResponse,
  SubsystemStatusResponse,
  Vehicle,
} from "../types/vyomastra";

interface MissionStore {
  health: HealthResponse | null;
  systemStatus: SubsystemStatusResponse | null;
  missions: Mission[];
  vehicles: Vehicle[];
  activeMissionId: string | null;
  selectedLaunchSite: {
    name: string;
    latitude_deg: number;
    longitude_deg: number;
    altitude_m: number;
  };
  cameraPreset: CameraPreset;
  simulationResult: SimulationRunResponse | null;
  simulationDetails: SimulationResultsResponse | null;
  simulationValidation: SimulationValidationResponse | null;
  environmentProviders: AtmosphericProviderInfo[];
  activeAtmosphericProfile: AtmosphericProfile | null;
  environmentError: string | null;
  selectedSampleIndex: number;
  simulating: boolean;
  simulationError: string | null;
  loading: boolean;
  error: string | null;

  fetchInitialData: () => Promise<void>;
  fetchEnvironmentProviders: () => Promise<void>;
  buildStandardProfile: () => Promise<AtmosphericProfile>;
  uploadAtmosphericProfile: (levels: AtmosphericLevel[]) => Promise<AtmosphericProfile>;
  retrieveFromProvider: (providerId: "era5" | "noaa_gfs" | "igra", stationId?: string) => Promise<void>;
  setSelectedSampleIndex: (idx: number) => void;
  createMission: (payload: MissionCreatePayload) => Promise<Mission>;
  deleteMission: (id: string) => Promise<void>;
  setActiveMissionId: (id: string | null) => void;
  setSelectedLaunchSite: (site: {
    name: string;
    latitude_deg: number;
    longitude_deg: number;
    altitude_m: number;
  }) => void;
  setCameraPreset: (preset: CameraPreset) => void;
  runSimulation: (payload: SimulationRunRequest) => Promise<SimulationRunResponse>;
  clearSimulation: () => void;
}

export const useMissionStore = create<MissionStore>((set, get) => ({
  health: null,
  systemStatus: null,
  missions: [],
  vehicles: [],
  activeMissionId: null,
  selectedLaunchSite: {
    name: "Satish Dhawan Space Centre (SDSC), Sriharikota",
    latitude_deg: 13.7199,
    longitude_deg: 80.2304,
    altitude_m: 10,
  },
  cameraPreset: "GLOBAL",
  simulationResult: null,
  simulationDetails: null,
  simulationValidation: null,
  environmentProviders: [],
  activeAtmosphericProfile: null,
  environmentError: null,
  selectedSampleIndex: 0,
  simulating: false,
  simulationError: null,
  loading: false,
  error: null,

  fetchInitialData: async () => {
    set({ loading: true, error: null });
    try {
      const [health, systemStatus, missions, vehicles, envProviders] = await Promise.all([
        api.getHealth(),
        api.getSystemStatus(),
        api.getMissions(),
        api.getVehicles(),
        api.getEnvironmentProviders().catch(() => []),
      ]);
      const currentActive = get().activeMissionId;
      const activeMissionId =
        currentActive && missions.some((m) => m.id === currentActive)
          ? currentActive
          : missions[0]?.id ?? null;

      set({
        health,
        systemStatus,
        missions,
        vehicles,
        environmentProviders: envProviders,
        activeMissionId,
        loading: false,
      });
    } catch (err) {
      set({
        loading: false,
        error: err instanceof Error ? err.message : "Backend API unreachable",
      });
    }
  },

  createMission: async (payload) => {
    const created = await api.createMission(payload);
    set((state) => ({
      missions: [created, ...state.missions],
      activeMissionId: created.id,
      selectedLaunchSite: {
        name: created.launch_site_name,
        latitude_deg: created.latitude_deg,
        longitude_deg: created.longitude_deg,
        altitude_m: created.launch_altitude_m,
      },
    }));
    return created;
  },

  deleteMission: async (id) => {
    await api.deleteMission(id);
    set((state) => {
      const remaining = state.missions.filter((m) => m.id !== id);
      return {
        missions: remaining,
        activeMissionId:
          state.activeMissionId === id ? remaining[0]?.id ?? null : state.activeMissionId,
      };
    });
  },

  setActiveMissionId: (id) => {
    const mission = get().missions.find((m) => m.id === id);
    set({
      activeMissionId: id,
      ...(mission
        ? {
            selectedLaunchSite: {
              name: mission.launch_site_name,
              latitude_deg: mission.latitude_deg,
              longitude_deg: mission.longitude_deg,
              altitude_m: mission.launch_altitude_m,
            },
          }
        : {}),
    });
  },

  setSelectedLaunchSite: (site) => set({ selectedLaunchSite: site }),
  setCameraPreset: (preset) => set({ cameraPreset: preset }),
  setSelectedSampleIndex: (idx) => set({ selectedSampleIndex: idx }),
  fetchEnvironmentProviders: async () => {
    const providers = await api.getEnvironmentProviders();
    set({ environmentProviders: providers });
  },
  buildStandardProfile: async () => {
    const site = get().selectedLaunchSite;
    set({ environmentError: null });
    const prof = await api.buildEnvironmentProfile({
      provider_id: "us76",
      latitude_deg: site.latitude_deg,
      longitude_deg: site.longitude_deg,
    });
    set({ activeAtmosphericProfile: prof });
    return prof;
  },
  uploadAtmosphericProfile: async (levels) => {
    const site = get().selectedLaunchSite;
    set({ environmentError: null });
    const prof = await api.buildEnvironmentProfile({
      provider_id: "user_uploaded",
      latitude_deg: site.latitude_deg,
      longitude_deg: site.longitude_deg,
      levels,
    });
    set({ activeAtmosphericProfile: prof });
    return prof;
  },
  retrieveFromProvider: async (providerId, stationId) => {
    const site = get().selectedLaunchSite;
    set({ environmentError: null });
    const ts = new Date().toISOString().slice(0, 13) + ":00:00Z";
    try {
      const prof =
        providerId === "era5"
          ? await api.retrieveEra5({ latitude_deg: site.latitude_deg, longitude_deg: site.longitude_deg, timestamp_utc: ts })
          : providerId === "noaa_gfs"
            ? await api.retrieveGfs({ latitude_deg: site.latitude_deg, longitude_deg: site.longitude_deg, timestamp_utc: ts })
            : await api.retrieveIgra({ latitude_deg: site.latitude_deg, longitude_deg: site.longitude_deg, timestamp_utc: ts, station_id: stationId });
      set({ activeAtmosphericProfile: prof });
    } catch (err) {
      set({ environmentError: err instanceof Error ? err.message : "Provider retrieval failed" });
    }
  },
  runSimulation: async (payload) => {
    set({ simulating: true, simulationError: null });
    try {
      const meta = await api.createSimulation(payload);
      const [details, validation] = await Promise.all([
        api.getSimulationResults(meta.simulation_id),
        api.validateSimulation(meta.simulation_id),
      ]);
      const compatResult: SimulationRunResponse = {
        data_category: details.data_category,
        vehicle_name: details.vehicle_name,
        integrator: String(details.solver_info.integrator ?? payload.integrator),
        terminated_by_ground_impact: Boolean(details.solver_info.terminated_by_ground_impact),
        summary: details.summary,
        samples: details.samples,
      };
      set({
        simulationResult: compatResult,
        simulationDetails: details,
        simulationValidation: validation,
        simulating: false,
      });
      return compatResult;
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Simulation failed";
      set({ simulating: false, simulationError: msg });
      throw err;
    }
  },
  clearSimulation: () =>
    set({
      simulationResult: null,
      simulationDetails: null,
      simulationValidation: null,
      simulationError: null,
    }),
}));
