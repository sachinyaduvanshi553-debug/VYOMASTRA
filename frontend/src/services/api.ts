import type { ForecastRequest, ForecastResponse } from "../types/forecast";
import type {
  AtmosphericLevel,
  AtmosphericProfile,
  AtmosphericProviderInfo,
  DatasetMetadata,
  HealthResponse,
  Mission,
  MissionCreatePayload,
  SimulationMetadataResponse,
  SimulationResultsResponse,
  SimulationRunRequest,
  SimulationRunResponse,
  SimulationValidationResponse,
  SubsystemStatusResponse,
  TelemetryRecord,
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
  createSimulation: (payload: SimulationRunRequest) =>
    request<SimulationMetadataResponse>("/api/v1/simulations", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  getSimulationResults: (simulationId: string) =>
    request<SimulationResultsResponse>(`/api/v1/simulations/${simulationId}/results`),
  validateSimulation: (simulationId: string) =>
    request<SimulationValidationResponse>(`/api/v1/simulations/${simulationId}/validate`, {
      method: "POST",
    }),
  runSimulation: (payload: SimulationRunRequest) =>
    request<SimulationRunResponse>("/api/v1/simulations/run", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  forecastTrajectory: (payload: ForecastRequest) =>
    request<ForecastResponse>("/api/v1/forecast", {
      method: "POST",
      body: JSON.stringify(payload),
    }),  getEnvironmentProviders: () =>
    request<AtmosphericProviderInfo[]>("/api/v1/environment/providers"),
  buildEnvironmentProfile: (payload: {
    provider_id: string;
    latitude_deg: number;
    longitude_deg: number;
    timestamp_utc?: string;
    levels?: AtmosphericLevel[];
  }) =>
    request<AtmosphericProfile>("/api/v1/environment/profile", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  retrieveEra5: (payload: {
    latitude_deg: number;
    longitude_deg: number;
    timestamp_utc: string;
  }) =>
    request<AtmosphericProfile>("/api/v1/environment/era5/retrieve", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  retrieveGfs: (payload: {
    latitude_deg: number;
    longitude_deg: number;
    timestamp_utc: string;
    lead_hour?: number;
  }) =>
    request<AtmosphericProfile>("/api/v1/environment/gfs/retrieve", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  retrieveIgra: (payload: {
    latitude_deg: number;
    longitude_deg: number;
    timestamp_utc: string;
    station_id?: string;
  }) =>
    request<AtmosphericProfile>("/api/v1/environment/igra/retrieve", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  getTelemetryRecords: (simulationId: string) =>
    request<{ simulation_id: string; total_records: number; records: TelemetryRecord[] }>(
      `/api/v1/telemetry/${simulationId}`
    ),
  getTelemetryDownloadUrl: (simulationId: string) =>
    `${API_BASE}/api/v1/telemetry/${simulationId}/download`,
  generateDataset: (payload: {
    dataset_name: string;
    vehicle_name: string;
    scenario_count: number;
    duration_s: number;
    sample_dt_s: number;
    dataset_seed: number;
  }) =>
    request<DatasetMetadata>("/api/v1/datasets/generate", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  listDatasets: () => request<DatasetMetadata[]>("/api/v1/datasets"),
  getDatasetQuality: (datasetId: string) =>
    request<Record<string, unknown>>(`/api/v1/datasets/${datasetId}/quality`),
  getDatasetDownloadUrl: (datasetId: string, split: "train" | "validation" | "test" = "train") =>
    `${API_BASE}/api/v1/datasets/${datasetId}/download?split=${split}`,
};

