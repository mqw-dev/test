from __future__ import annotations

import asyncio
import random

from app.schemas import (
    FailureTag,
    GenerationError,
    GenerationResult,
    SimulationOptions,
    StepPlan,
    StepResult,
    StepStatus,
)
from app.utils import stable_hash_to_int


class MockGenerator:
    """Fake generator to simulate success/failure/latency deterministically."""

    async def run_step(
        self,
        task_id: str,
        step: StepPlan,
        simulate: SimulationOptions,
    ) -> StepResult:
        if simulate.delay_ms:
            await asyncio.sleep(simulate.delay_ms / 1000.0)

        seed_base = simulate.seed if simulate.seed is not None else 0
        step_seed = seed_base + stable_hash_to_int(f"{task_id}:{step.step_name}")
        rng = random.Random(step_seed)

        outputs: list[GenerationResult] = []
        for output_idx in range(step.expected_count):
            if rng.random() < simulate.failure_rate:
                continue

            output_id = f"{step.step_name}_{output_idx + 1}"
            outputs.append(
                GenerationResult(
                    output_id=output_id,
                    artifact_url=f"mock://{task_id}/{step.step_name}/{output_idx + 1}.png",
                    metadata={"step_name": step.step_name, "index": output_idx + 1},
                )
            )

        success_count = len(outputs)
        failed_count = step.expected_count - success_count

        if failed_count > 0:
            error = GenerationError(
                code="RANDOM_STEP_FAILURE",
                message=(
                    f"Step '{step.step_name}' had random failures: "
                    f"{success_count} success, {failed_count} failed"
                ),
                step_name=step.step_name,
                failure_tag=FailureTag.RANDOM_FAILURE,
            )
            return StepResult(
                step_name=step.step_name,
                status=StepStatus.FAILED,
                expected_count=step.expected_count,
                success_count=success_count,
                failed_count=failed_count,
                duration_ms=0,
                outputs=outputs,
                error=error,
            )

        return StepResult(
            step_name=step.step_name,
            status=StepStatus.COMPLETED,
            expected_count=step.expected_count,
            success_count=success_count,
            failed_count=0,
            duration_ms=0,
            outputs=outputs,
            error=None,
        )
