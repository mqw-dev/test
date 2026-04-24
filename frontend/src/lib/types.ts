export type WorkflowMode =
  | "auto"
  | "normal_single"
  | "front_back_split"
  | "model_bg_single_step";
export type ProviderType = "mock" | "openai_compatible";
export type ProviderRequestType = ProviderType | "real";

export type TaskStatus = "pending" | "running" | "completed" | "failed" | string;
export type StepStatus = "pending" | "completed" | "failed" | "skipped" | string;

export interface SimulationOptions {
  fail_steps?: string[];
  delay_ms?: number;
  failure_rate?: number;
  seed?: number | null;
}

export interface TaskCreateRequest {
  mode?: WorkflowMode;
  provider?: ProviderRequestType;
  count?: number;
  front_asset_url?: string | null;
  back_asset_url?: string | null;
  model_asset_url?: string | null;
  background_asset_url?: string | null;
  prompt?: string | null;
  metadata?: Record<string, unknown>;
  simulate?: SimulationOptions;
}

export interface GenerationResult {
  output_id: string;
  artifact_url: string;
  metadata: Record<string, unknown>;
}

export interface GenerationError {
  code: string;
  message: string;
  step_name?: string | null;
  failure_tag?: string | null;
}

export interface StepResult {
  step_name: string;
  status: StepStatus;
  expected_count: number;
  success_count: number;
  failed_count: number;
  duration_ms: number;
  outputs: GenerationResult[];
  error?: GenerationError | null;
}

export interface TaskAggregate {
  expected_count: number;
  success_count: number;
  failed_count: number;
  invariant_holds: boolean;
}

export interface TaskStatusResponse {
  task_id: string;
  trace_id: string;
  mode: WorkflowMode;
  provider_requested: ProviderType;
  provider_used: ProviderType;
  fallback_used: boolean;
  status: TaskStatus;
  expected_count: number;
  success_count: number;
  failed_count: number;
  steps: StepResult[];
  results: GenerationResult[];
  errors: GenerationError[];
  aggregate?: TaskAggregate | null;
  created_at: string;
  updated_at: string;
}
