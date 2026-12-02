export interface Mission {
  id: string;
  mission_identifier: string;
  name: string;
  mission_type: string;
  vehicle_id: string | null;
  vehicle_name: string;
  launch_site_name: string;
  latitude_deg: number;
  longitude_deg: number;
  launch_altitude_m: number;
  launch_azimuth_deg: number;
  launch_datetime_utc: string;
  target_orbit_type: string;
  target_altitude_km: number | null;
  target_inclination_deg: number | null;
  target_eccentricity: number | null;
  payload_mass_kg: number;
  simulation_duration_s: number;
  simulation_mode: "3-DOF" | "6-DOF";
  atmospheric_model: string;
  integrator: string;
  notes: string | null;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface MissionCreatePayload {
  mission_identifier: string;
  name: string;
  mission_type: string;
  vehicle_id?: string | null;
  vehicle_name: string;
  launch_site_name: string;
  latitude_deg: number;
  longitude_deg: number;
  launch_altitude_m: number;
  launch_azimuth_deg: number;
  launch_datetime_utc: string;
  target_orbit_type: string;
  target_altitude_km: number;
  target_inclination_deg: number;
  target_eccentricity: number;
  payload_mass_kg: number;
  simulation_duration_s: number;
  simulation_mode: "3-DOF" | "6-DOF";
  atmospheric_model: string;
  integrator: string;
  notes?: string;
}

export interface StageConfig {
  stage_number: number;
  name: string;
  propellant_type?: string | null;
  engine_name?: string | null;
  num_engines?: number | null;
  dry_mass_kg?: number | null;
  propellant_mass_kg?: number | null;
  thrust_vac_kn?: number | null;
  thrust_sl_kn?: number | null;
  isp_vac_s?: number | null;
  isp_sl_s?: number | null;
  burn_duration_s?: number | null;
  notes?: string | null;
}

export interface Vehicle {
  id: string;
  name: string;
  manufacturer: string;
  category: string;
  num_stages: number;
  dry_mass_kg: number | null;
  propellant_mass_kg: number | null;
  max_payload_leo_kg: number | null;
  reference_area_m2: number | null;
  length_m: number | null;
  diameter_m: number | null;
  stages: StageConfig[];
  is_preset: boolean;
  is_complete_6dof_model: boolean;
  unavailable_parameters: string[];
  missing_data_explanation: string | null;
  data_source: string;
}

export interface HealthResponse {
  status: string;
  service: string;
  version: string;
  environment: string;
  timestamp_utc: string;
  database: {
    status: string;
    backend: string;
    error?: string | null;
  };
}

export interface SubsystemInfo {
  name: string;
  status: string;
  message: string;
}

export interface ExternalProviderStatus {
  provider: string;
  status: string;
  configured: boolean;
  category: string;
}

export interface SubsystemStatusResponse {
  subsystems: SubsystemInfo[];
  external_providers: ExternalProviderStatus[];
  simulation_engine_status: string;
  ai_model_status: string;
  data_sources_summary: Record<string, string>;
}

export type CameraPreset =
  | "GLOBAL"
  | "LAUNCH_SITE"
  | "ROCKET_TRACKING"
  | "FLIGHT"
  | "ORBITAL";
