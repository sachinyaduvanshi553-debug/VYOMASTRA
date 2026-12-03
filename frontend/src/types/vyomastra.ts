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
  | "ROCKET_CHASE"
  | "SIDE_VIEW"
  | "ORBITAL"
  | "FREE_CAMERA";

export interface SimulationRunRequest {
  mission_id?: string | null;
  vehicle_id?: string | null;
  vehicle_name?: string | null;
  latitude_deg: number;
  longitude_deg: number;
  launch_altitude_m: number;
  launch_azimuth_deg: number;
  launch_elevation_deg: number;
  payload_mass_kg: number;
  duration_s: number;
  integrator: "RK45" | "DOP853";
  sample_dt_s: number;
  include_j2: boolean;
  environment_provider?: string;
  environment_profile_id?: string | null;
}

export interface TrajectorySample {
  t_s: number;
  lat_deg: number;
  lon_deg: number;
  altitude_m: number;
  r_eci_m?: number[] | null;
  v_eci_m_s?: number[] | null;
  a_eci_m_s2?: number[] | null;
  q_body_to_eci?: number[] | null;
  omega_body_rad_s?: number[] | null;
  speed_m_s: number;
  mach: number;
  dynamic_pressure_pa: number;
  thrust_n: number;
  drag_n: number;
  mass_kg: number;
  propellant_remaining_kg: number;
  roll_deg: number;
  pitch_deg: number;
  yaw_deg: number;
  temperature_k: number;
  pressure_pa?: number | null;
  density_kg_m3: number;
  wind_u_m_s?: number | null;
  wind_v_m_s?: number | null;
  wind_w_m_s?: number | null;
  atmospheric_provider?: string | null;
  environment_quality_flag?: string | null;
  flight_phase: string;
}

export interface SimulationSummary {
  apogee_km: number;
  max_velocity_m_s: number;
  max_dynamic_pressure_kpa: number;
  max_mach: number;
  total_burn_duration_s: number;
  simulated_duration_s: number;
  sample_count: number;
}

export interface SimulationRunResponse {
  data_category: string;
  vehicle_name: string;
  integrator: string;
  terminated_by_ground_impact: boolean;
  summary: SimulationSummary;
  samples: TrajectorySample[];
}

export interface SimulationEvent {
  time_s: number;
  event_type: string;
  description: string;
}

export interface SimulationMetadataResponse {
  simulation_id: string;
  status: string;
  start_time_utc: string;
  end_time_utc: string;
  data_category: string;
  vehicle_name: string;
  solver_info: Record<string, unknown>;
  summary: SimulationSummary;
  events: SimulationEvent[];
  warnings: string[];
}

export interface SimulationResultsResponse extends SimulationMetadataResponse {
  samples: TrajectorySample[];
}

export interface SimulationValidationResponse {
  simulation_id: string;
  valid: boolean;
  checks: Record<string, boolean>;
  metrics: Record<string, unknown>;
  errors: string[];
}

export interface AtmosphericProviderInfo {
  provider_id: string;
  name: string;
  data_type: string;
  status: string;
  configured: boolean;
  details: string;
}

export interface AtmosphericLevel {
  altitude_m: number;
  geopotential_altitude_m?: number | null;
  temperature_k?: number | null;
  pressure_pa?: number | null;
  density_kg_m3?: number | null;
  relative_humidity_pct?: number | null;
  wind_u_m_s?: number | null;
  wind_v_m_s?: number | null;
  wind_w_m_s?: number | null;
  quality_flag: string;
}

export interface AtmosphericMetadata {
  data_type: string;
  provider: string;
  dataset_identifier: string;
  data_source: string;
  timestamp_utc: string;
  retrieval_timestamp_utc: string;
  latitude_deg: number;
  longitude_deg: number;
  altitude_type: string;
  quality_flags: string[];
  warnings: string[];
  station_id?: string | null;
  station_distance_km?: number | null;
  observation_age_hours?: number | null;
  forecast_cycle_utc?: string | null;
  forecast_lead_hours?: number | null;
  cached: boolean;
}

export interface AtmosphericProfile {
  profile_id: string;
  metadata: AtmosphericMetadata;
  levels: AtmosphericLevel[];
  min_altitude_m: number;
  max_altitude_m: number;
  missing_fields_summary: string[];
  interpolation_method: string;
}

export interface TelemetryRecord {
  simulation_id: string;
  sequence_number: number;
  simulation_time_s: number;
  wall_time_utc: string;
  lat_deg: number;
  lon_deg: number;
  altitude_m: number;
  speed_m_s: number;
  mach: number;
  roll_deg: number;
  pitch_deg: number;
  yaw_deg: number;
  total_mass_kg: number;
  propellant_remaining_kg: number;
  flight_phase: string;
  thrust_n: number;
  drag_n: number;
  temperature_k?: number | null;
  pressure_pa?: number | null;
  density_kg_m3?: number | null;
  wind_u_m_s?: number | null;
  wind_v_m_s?: number | null;
  dynamic_pressure_pa: number;
  atmospheric_provider: string;
  environment_quality_flag: string;
}

export interface DatasetMetadata {
  dataset_id: string;
  dataset_name: string;
  dataset_version: string;
  job_status: "QUEUED" | "RUNNING" | "COMPLETED" | "FAILED" | "CANCELLED";
  created_at_utc: string;
  completed_at_utc?: string | null;
  physics_engine_version: string;
  vehicle_name: string;
  environment_source: string;
  dataset_seed: number;
  sample_dt_s: number;
  input_history_s: number;
  prediction_horizons_s: number[];
  scenario_count: number;
  total_samples: number;
  size_bytes: number;
  split_counts: Record<string, number>;
  validation_status: string;
  ai_model_status: string;
  error_message?: string | null;
}
