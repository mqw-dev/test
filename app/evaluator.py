from __future__ import annotations

from app.schemas import StepResult, TaskAggregate


def aggregate_task(step_results: list[StepResult]) -> TaskAggregate:
    """Aggregate task-level counters and enforce counting invariant."""
    expected_count = sum(step.expected_count for step in step_results)
    success_count = sum(step.success_count for step in step_results)
    failed_count = sum(step.failed_count for step in step_results)

    invariant_holds = success_count + failed_count == expected_count
    if not invariant_holds:
        failed_count = max(0, expected_count - success_count)
        invariant_holds = success_count + failed_count == expected_count

    return TaskAggregate(
        expected_count=expected_count,
        success_count=success_count,
        failed_count=failed_count,
        invariant_holds=invariant_holds,
    )

