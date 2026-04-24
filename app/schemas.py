from __future__ import annotations

from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator

from app.utils import utc_now_iso


class WorkflowMode(str, Enum):
    AUTO = "auto"
    NORMAL_SINGLE = "normal_single"
    FRONT_BACK_SPLIT = "front_back_split"
    MODEL_BG_SINGLE_STEP = "model_bg_single_step"


class ProviderType(str, Enum):
    MOCK = "mock"
    OPENAI_COMPATIBLE = "openai_compatible"


class FailureTag(str, Enum):
    INPUT_INVALID = "input_invalid"
    FORCED_STEP_FAILURE = "forced_step_failure"
    FAIL_FAST_SKIPPED = "fail_fast_skipped"
    PROVIDER_TIMEOUT = "provider_timeout"
    PROVIDER_API_ERROR = "provider_api_error"
    PROVIDER_FALLBACK = "provider_fallback"
    RANDOM_FAILURE = "random_failure"


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class StepStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class SimulationOptions(BaseModel):
    fail_steps: list[str] = Field(default_factory=list, description="Force selected steps to fail.")
    delay_ms: int = Field(default=0, ge=0, le=10_000, description="Mock latency per step.")
    failure_rate: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Random failure rate for one output unit in a step.",
    )
    seed: int | None = Field(default=None, description="Deterministic seed for random simulation.")


class TaskCreateRequest(BaseModel):
    mode: WorkflowMode = WorkflowMode.AUTO
    provider: ProviderType = ProviderType.MOCK
    count: int = Field(default=1, ge=1, le=8)

    front_asset_url: str | None = None
    back_asset_url: str | None = None
    model_asset_url: str | None = None
    background_asset_url: str | None = None

    prompt: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    simulate: SimulationOptions = Field(default_factory=SimulationOptions)

    @field_validator("provider", mode="before")
    @classmethod
    def normalize_provider_alias(cls, value: Any) -> Any:
        if isinstance(value, str) and value.strip().lower() == "real":
            return ProviderType.OPENAI_COMPATIBLE
        return value

    @property
    def has_front_back_pair(self) -> bool:
        return bool(self.front_asset_url and self.back_asset_url)

    @property
    def has_model_bg_pair(self) -> bool:
        return bool(self.model_asset_url and self.background_asset_url)


class GenerationResult(BaseModel):
    output_id: str
    artifact_url: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class GenerationError(BaseModel):
    code: str
    message: str
    step_name: str | None = None
    failure_tag: FailureTag | None = None


class StepPlan(BaseModel):
    step_name: str
    expected_count: int = Field(ge=0)
    critical: bool = True


class StepResult(BaseModel):
    step_name: str
    status: StepStatus
    expected_count: int = Field(ge=0)
    success_count: int = Field(ge=0)
    failed_count: int = Field(ge=0)
    duration_ms: int = Field(default=0, ge=0)
    outputs: list[GenerationResult] = Field(default_factory=list)
    error: GenerationError | None = None


class TaskAggregate(BaseModel):
    expected_count: int = Field(ge=0)
    success_count: int = Field(ge=0)
    failed_count: int = Field(ge=0)
    invariant_holds: bool = True


class Task(BaseModel):
    task_id: str
    trace_id: str
    request: TaskCreateRequest
    mode: WorkflowMode
    provider_requested: ProviderType = ProviderType.MOCK
    provider_used: ProviderType = ProviderType.MOCK
    fallback_used: bool = False
    status: TaskStatus = TaskStatus.PENDING
    step_plan: list[StepPlan] = Field(default_factory=list)

    expected_count: int = 0
    success_count: int = 0
    failed_count: int = 0

    steps: list[StepResult] = Field(default_factory=list)
    results: list[GenerationResult] = Field(default_factory=list)
    errors: list[GenerationError] = Field(default_factory=list)
    aggregate: TaskAggregate | None = None

    created_at: str = Field(default_factory=utc_now_iso)
    updated_at: str = Field(default_factory=utc_now_iso)

    @classmethod
    def build_new(cls, request: TaskCreateRequest, mode: WorkflowMode, step_plan: list[StepPlan]) -> "Task":
        return cls(
            task_id=f"task_{uuid4()}",
            trace_id=f"trace_{uuid4()}",
            request=request,
            mode=mode,
            provider_requested=request.provider,
            provider_used=request.provider,
            step_plan=step_plan,
            expected_count=sum(step.expected_count for step in step_plan),
        )


class TaskStatusResponse(BaseModel):
    task_id: str
    trace_id: str
    mode: WorkflowMode
    provider_requested: ProviderType
    provider_used: ProviderType
    fallback_used: bool
    status: TaskStatus
    expected_count: int
    success_count: int
    failed_count: int
    steps: list[StepResult]
    results: list[GenerationResult]
    errors: list[GenerationError]
    aggregate: TaskAggregate | None = None
    created_at: str
    updated_at: str

    @classmethod
    def from_task(cls, task: Task) -> "TaskStatusResponse":
        return cls(
            task_id=task.task_id,
            trace_id=task.trace_id,
            mode=task.mode,
            provider_requested=task.provider_requested,
            provider_used=task.provider_used,
            fallback_used=task.fallback_used,
            status=task.status,
            expected_count=task.expected_count,
            success_count=task.success_count,
            failed_count=task.failed_count,
            steps=task.steps,
            results=task.results,
            errors=task.errors,
            aggregate=task.aggregate,
            created_at=task.created_at,
            updated_at=task.updated_at,
        )
