import { create } from "zustand";
import { api } from "../services/api";
import type {
  CameraPreset,
  HealthResponse,
  Mission,
  MissionCreatePayload,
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
  loading: boolean;
  error: string | null;

  fetchInitialData: () => Promise<void>;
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
  loading: false,
  error: null,

  fetchInitialData: async () => {
    set({ loading: true, error: null });
    try {
      const [health, systemStatus, missions, vehicles] = await Promise.all([
        api.getHealth(),
        api.getSystemStatus(),
        api.getMissions(),
        api.getVehicles(),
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
}));
