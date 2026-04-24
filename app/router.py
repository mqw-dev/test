from __future__ import annotations

from app.schemas import StepPlan, TaskCreateRequest, WorkflowMode


def resolve_mode(request: TaskCreateRequest) -> WorkflowMode:
    """
    Resolve workflow mode with explicit priority:
    1) front+back split
    2) model+background single-step
    3) normal single
    """
    if request.mode != WorkflowMode.AUTO:
        return request.mode

    if request.has_front_back_pair:
        return WorkflowMode.FRONT_BACK_SPLIT

    if request.has_model_bg_pair:
        return WorkflowMode.MODEL_BG_SINGLE_STEP

    return WorkflowMode.NORMAL_SINGLE


def build_step_plan(mode: WorkflowMode, request: TaskCreateRequest) -> list[StepPlan]:
    """Build ordered execution steps for the chosen mode."""
    if mode == WorkflowMode.NORMAL_SINGLE:
        return [StepPlan(step_name="generate", expected_count=request.count, critical=True)]

    if mode == WorkflowMode.FRONT_BACK_SPLIT:
        return [
            StepPlan(step_name="front", expected_count=request.count, critical=True),
            StepPlan(step_name="back", expected_count=request.count, critical=True),
        ]

    if mode == WorkflowMode.MODEL_BG_SINGLE_STEP:
        return [StepPlan(step_name="model_bg_single_step", expected_count=request.count, critical=True)]

    raise ValueError(f"Unsupported workflow mode: {mode}")

