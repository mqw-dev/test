import asyncio

from app.orchestrator import Orchestrator
from app.router import build_step_plan
from app.schemas import StepStatus, Task, TaskCreateRequest, TaskStatus, WorkflowMode


def _run(coro):
    return asyncio.run(coro)


def _build_task(request: TaskCreateRequest, mode: WorkflowMode) -> Task:
    step_plan = build_step_plan(mode, request)
    return Task.build_new(request=request, mode=mode, step_plan=step_plan)


def test_front_back_fail_fast_skips_back_step() -> None:
    request = TaskCreateRequest(
        mode=WorkflowMode.FRONT_BACK_SPLIT,
        count=1,
        front_asset_url="https://example.com/front.png",
        back_asset_url="https://example.com/back.png",
        simulate={"fail_steps": ["front"]},
    )
    task = _build_task(request, WorkflowMode.FRONT_BACK_SPLIT)
    executed = _run(Orchestrator().execute(task))

    assert executed.status == TaskStatus.FAILED
    assert len(executed.steps) == 2
    assert executed.steps[0].status == StepStatus.FAILED
    assert executed.steps[1].status == StepStatus.SKIPPED
    assert executed.steps[0].error and executed.steps[0].error.failure_tag == "forced_step_failure"
    assert executed.steps[1].error and executed.steps[1].error.failure_tag == "fail_fast_skipped"
    assert executed.failed_count == 2
    assert executed.success_count == 0
    assert executed.aggregate and executed.aggregate.invariant_holds


def test_front_back_back_failure_after_front_success() -> None:
    request = TaskCreateRequest(
        mode=WorkflowMode.FRONT_BACK_SPLIT,
        count=1,
        front_asset_url="https://example.com/front.png",
        back_asset_url="https://example.com/back.png",
        simulate={"fail_steps": ["back"]},
    )
    task = _build_task(request, WorkflowMode.FRONT_BACK_SPLIT)
    executed = _run(Orchestrator().execute(task))

    assert executed.status == TaskStatus.FAILED
    assert executed.steps[0].status == StepStatus.COMPLETED
    assert executed.steps[1].status == StepStatus.FAILED
    assert executed.steps[1].error and executed.steps[1].error.failure_tag == "forced_step_failure"
    assert executed.expected_count == 2
    assert executed.success_count == 1
    assert executed.failed_count == 1
    assert executed.aggregate and executed.aggregate.invariant_holds


def test_model_bg_single_step_success() -> None:
    request = TaskCreateRequest(
        mode=WorkflowMode.MODEL_BG_SINGLE_STEP,
        count=2,
        model_asset_url="https://example.com/model.png",
        background_asset_url="https://example.com/bg.png",
    )
    task = _build_task(request, WorkflowMode.MODEL_BG_SINGLE_STEP)
    executed = _run(Orchestrator().execute(task))

    assert executed.status == TaskStatus.COMPLETED
    assert len(executed.steps) == 1
    assert executed.steps[0].status == StepStatus.COMPLETED
    assert executed.steps[0].duration_ms >= 0
    assert executed.expected_count == 2
    assert executed.success_count == 2
    assert executed.failed_count == 0
    assert executed.aggregate and executed.aggregate.invariant_holds


def test_count_invariant_under_random_failures() -> None:
    request = TaskCreateRequest(
        mode=WorkflowMode.NORMAL_SINGLE,
        count=4,
        simulate={"failure_rate": 0.45, "seed": 1234},
    )
    task = _build_task(request, WorkflowMode.NORMAL_SINGLE)
    executed = _run(Orchestrator().execute(task))

    assert executed.expected_count == 4
    assert executed.success_count + executed.failed_count == executed.expected_count
    assert executed.aggregate and executed.aggregate.invariant_holds
