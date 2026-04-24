from __future__ import annotations

from fastapi import HTTPException

from app.schemas import StepPlan, TaskCreateRequest, WorkflowMode


def validate_forced_mode_compatibility(request: TaskCreateRequest) -> None:
    """Validate forced mode constraints."""
    if request.mode == WorkflowMode.FRONT_BACK_SPLIT and not request.has_front_back_pair:
        raise HTTPException(
            status_code=400,
            detail="mode=front_back_split requires both front_asset_url and back_asset_url",
        )

    if request.mode == WorkflowMode.MODEL_BG_SINGLE_STEP and not request.has_model_bg_pair:
        raise HTTPException(
            status_code=400,
            detail="mode=model_bg_single_step requires model_asset_url and background_asset_url",
        )


def validate_simulation_options(request: TaskCreateRequest, step_plan: list[StepPlan]) -> None:
    """Validate simulate.fail_steps against the concrete step plan."""
    step_names = {step.step_name for step in step_plan}
    invalid_steps = [name for name in request.simulate.fail_steps if name not in step_names]
    if invalid_steps:
        raise HTTPException(
            status_code=400,
            detail=f"simulate.fail_steps contains unknown step names: {invalid_steps}",
        )

