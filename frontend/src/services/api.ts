import type {
  HealthResponse,
  Mission,
  MissionCreatePayload,
  SubsystemStatusResponse,
  Vehicle,
} from "../types/vyomastra";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options?.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    let detail = `HTTP ${response.status}`;
    try {
      const err = await response.json();
      detail = err.detail || detail;
    } catch {
      // ignore parse failure
    }
    throw new Error(detail);
  }

  if (response.status === 204) {
    return undefined as T;
  }
  return response.json() as Promise<T>;
}

export const api = {
  getHealth: () => request<HealthResponse>("/api/v1/health"),
  getSystemStatus: () => request<SubsystemStatusResponse>("/api/v1/system/status"),
  getMissions: () => request<Mission[]>("/api/v1/missions"),
  createMission: (payload: MissionCreatePayload) =>
    request<Mission>("/api/v1/missions", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  deleteMission: (id: string) =>
    request<void>(`/api/v1/missions/${id}`, { method: "DELETE" }),
  getVehicles: () => request<Vehicle[]>("/api/v1/vehicles"),
};
