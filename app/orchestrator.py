from __future__ import annotations

import os
from typing import Mapping

from app.evaluator import aggregate_task
from app.observability import log_event, now_ms
from app.providers import (
    MockStepProvider,
    OpenAICompatibleStepProvider,
    ProviderExecutionError,
    StepProvider,
)
from app.schemas import (
    FailureTag,
    GenerationError,
    ProviderType,
    StepPlan,
    StepResult,
    StepStatus,
    Task,
    TaskStatus,
    WorkflowMode,
)
from app.utils import utc_now_iso


def _default_providers() -> dict[ProviderType, StepProvider]:
    return {
        ProviderType.MOCK: MockStepProvider(),
        ProviderType.OPENAI_COMPATIBLE: OpenAICompatibleStepProvider(),
    }


def _fallback_to_mock_enabled() -> bool:
    value = os.getenv("AIGC_FALLBACK_TO_MOCK", "1").strip().lower()
    return value not in {"0", "false", "no", "off"}


class Orchestrator:
    """Execute step plan and update task state."""

    def __init__(self, providers: Mapping[ProviderType, StepProvider] | None = None) -> None:
        self.providers: dict[ProviderType, StepProvider] = dict(providers) if providers else _default_providers()
        if ProviderType.MOCK not in self.providers:
            self.providers[ProviderType.MOCK] = MockStepProvider()

    def _provider_or_mock(self, provider: ProviderType) -> tuple[ProviderType, StepProvider]:
        resolved = self.providers.get(provider)
        if resolved is None:
            return ProviderType.MOCK, self.providers[ProviderType.MOCK]
        return provider, resolved

    @staticmethod
    def _forced_failure(step: StepPlan) -> StepResult:
        error = GenerationError(
            code="FORCED_STEP_FAILURE",
            message=f"Step '{step.step_name}' was forced to fail by simulate.fail_steps",
            step_name=step.step_name,
            failure_tag=FailureTag.FORCED_STEP_FAILURE,
        )
        return StepResult(
            step_name=step.step_name,
            status=StepStatus.FAILED,
            expected_count=step.expected_count,
            success_count=0,
            failed_count=step.expected_count,
            duration_ms=0,
            outputs=[],
            error=error,
        )

    @staticmethod
    def _skipped_fail_fast(step: StepPlan) -> StepResult:
        skipped_error = GenerationError(
            code="STEP_SKIPPED_FAIL_FAST",
            message=f"Step '{step.step_name}' skipped because an earlier critical step failed",
            step_name=step.step_name,
            failure_tag=FailureTag.FAIL_FAST_SKIPPED,
        )
        return StepResult(
            step_name=step.step_name,
            status=StepStatus.SKIPPED,
            expected_count=step.expected_count,
            success_count=0,
            failed_count=step.expected_count,
            duration_ms=0,
            outputs=[],
            error=skipped_error,
        )

    @staticmethod
    def _provider_failed(step: StepPlan, error: ProviderExecutionError, duration_ms: int) -> StepResult:
        return StepResult(
            step_name=step.step_name,
            status=StepStatus.FAILED,
            expected_count=step.expected_count,
            success_count=0,
            failed_count=step.expected_count,
            duration_ms=duration_ms,
            outputs=[],
            error=GenerationError(
                code=error.code,
                message=error.message,
                step_name=step.step_name,
                failure_tag=error.failure_tag,
            ),
        )

    async def execute(self, task: Task) -> Task:
        task.status = TaskStatus.RUNNING
        task.updated_at = utc_now_iso()

        requested_provider = task.request.provider
        resolved_provider, _ = self._provider_or_mock(requested_provider)
        task.provider_requested = requested_provider
        task.provider_used = resolved_provider
        task.fallback_used = resolved_provider != requested_provider

        fail_fast_triggered = False
        step_results: list[StepResult] = []
        all_errors: list[GenerationError] = []
        all_outputs = []

        log_event(
            "task_started",
            trace_id=task.trace_id,
            task_id=task.task_id,
            mode=task.mode,
            provider_requested=task.provider_requested,
            provider_used=task.provider_used,
        )

        for step in task.step_plan:
            if fail_fast_triggered:
                skipped_step = self._skipped_fail_fast(step)
                step_results.append(skipped_step)
                all_errors.append(skipped_step.error)  # type: ignore[arg-type]
                log_event(
                    "step_finished",
                    trace_id=task.trace_id,
                    task_id=task.task_id,
                    mode=task.mode,
                    step=step.step_name,
                    status=skipped_step.status,
                    provider=task.provider_used,
                    duration_ms=skipped_step.duration_ms,
                    error_code=skipped_step.error.code if skipped_step.error else None,
                    failure_tag=skipped_step.error.failure_tag if skipped_step.error else None,
                )
                continue

            if step.step_name in task.request.simulate.fail_steps:
                forced_step = self._forced_failure(step)
                step_results.append(forced_step)
                all_errors.append(forced_step.error)  # type: ignore[arg-type]
                log_event(
                    "step_finished",
                    trace_id=task.trace_id,
                    task_id=task.task_id,
                    mode=task.mode,
                    step=step.step_name,
                    status=forced_step.status,
                    provider=task.provider_used,
                    duration_ms=forced_step.duration_ms,
                    error_code=forced_step.error.code if forced_step.error else None,
                    failure_tag=forced_step.error.failure_tag if forced_step.error else None,
                )
                if task.mode == WorkflowMode.FRONT_BACK_SPLIT and step.critical:
                    fail_fast_triggered = True
                continue

            step_started_ms = now_ms()
            provider_for_step, provider_runner = self._provider_or_mock(task.provider_used)
            task.provider_used = provider_for_step

            try:
                step_result = await provider_runner.run_step(task.task_id, step, task.request)
            except ProviderExecutionError as provider_error:
                if provider_for_step == ProviderType.OPENAI_COMPATIBLE and _fallback_to_mock_enabled():
                    task.provider_used = ProviderType.MOCK
                    task.fallback_used = True
                    fallback_warning = GenerationError(
                        code="PROVIDER_FALLBACK",
                        message=(
                            f"Provider openai_compatible failed on step '{step.step_name}', "
                            "fallback to mock provider"
                        ),
                        step_name=step.step_name,
                        failure_tag=FailureTag.PROVIDER_FALLBACK,
                    )
                    all_errors.append(fallback_warning)
                    log_event(
                        "provider_fallback",
                        trace_id=task.trace_id,
                        task_id=task.task_id,
                        mode=task.mode,
                        step=step.step_name,
                        provider_requested=task.provider_requested,
                        provider_used=task.provider_used,
                        error_code=fallback_warning.code,
                        failure_tag=fallback_warning.failure_tag,
                    )
                    fallback_runner = self.providers[ProviderType.MOCK]
                    step_result = await fallback_runner.run_step(task.task_id, step, task.request)
                else:
                    duration_ms = max(0, now_ms() - step_started_ms)
                    step_result = self._provider_failed(step, provider_error, duration_ms)

            step_result.duration_ms = max(step_result.duration_ms, now_ms() - step_started_ms)
            step_results.append(step_result)
            all_outputs.extend(step_result.outputs)
            if step_result.error:
                all_errors.append(step_result.error)

            if task.mode == WorkflowMode.FRONT_BACK_SPLIT and step.critical and step_result.status == StepStatus.FAILED:
                fail_fast_triggered = True

            log_event(
                "step_finished",
                trace_id=task.trace_id,
                task_id=task.task_id,
                mode=task.mode,
                step=step.step_name,
                status=step_result.status,
                provider=task.provider_used,
                duration_ms=step_result.duration_ms,
                error_code=step_result.error.code if step_result.error else None,
                failure_tag=step_result.error.failure_tag if step_result.error else None,
            )

        aggregate = aggregate_task(step_results)
        task.steps = step_results
        task.results = all_outputs
        task.errors = all_errors
        task.aggregate = aggregate
        task.expected_count = aggregate.expected_count
        task.success_count = aggregate.success_count
        task.failed_count = aggregate.failed_count
        task.status = TaskStatus.COMPLETED if aggregate.failed_count == 0 else TaskStatus.FAILED
        task.updated_at = utc_now_iso()
        primary_error = next((error for error in all_errors if error is not None), None)

        log_event(
            "task_finished",
            trace_id=task.trace_id,
            task_id=task.task_id,
            mode=task.mode,
            status=task.status,
            provider_requested=task.provider_requested,
            provider_used=task.provider_used,
            fallback_used=task.fallback_used,
            expected_count=task.expected_count,
            success_count=task.success_count,
            failed_count=task.failed_count,
            error_code=primary_error.code if primary_error else None,
            failure_tag=primary_error.failure_tag if primary_error else None,
        )
        return task
