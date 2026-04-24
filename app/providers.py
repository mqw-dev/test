from __future__ import annotations

import asyncio
import os
from typing import Protocol

import httpx

from app.mock_generator import MockGenerator
from app.schemas import FailureTag, GenerationResult, StepPlan, StepResult, StepStatus, TaskCreateRequest


class ProviderExecutionError(Exception):
    def __init__(self, code: str, message: str, failure_tag: FailureTag) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.failure_tag = failure_tag


class StepProvider(Protocol):
    async def run_step(
        self,
        task_id: str,
        step: StepPlan,
        request: TaskCreateRequest,
    ) -> StepResult: ...


class MockStepProvider:
    def __init__(self, generator: MockGenerator | None = None) -> None:
        self.generator = generator or MockGenerator()

    async def run_step(
        self,
        task_id: str,
        step: StepPlan,
        request: TaskCreateRequest,
    ) -> StepResult:
        return await self.generator.run_step(task_id=task_id, step=step, simulate=request.simulate)


class OpenAICompatibleStepProvider:
    def __init__(
        self,
        *,
        base_url: str | None = None,
        api_key: str | None = None,
        model: str | None = None,
        timeout_s: float | None = None,
    ) -> None:
        self.base_url = (base_url or os.getenv("OPENAI_BASE_URL") or "https://api.openai.com/v1").rstrip("/")
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model or os.getenv("OPENAI_MODEL") or "gpt-4o-mini"
        timeout_env = timeout_s if timeout_s is not None else os.getenv("AIGC_PROVIDER_TIMEOUT_S")
        self.timeout_s = float(timeout_env) if timeout_env else 20.0

    async def run_step(
        self,
        task_id: str,
        step: StepPlan,
        request: TaskCreateRequest,
    ) -> StepResult:
        if request.simulate.delay_ms:
            await asyncio.sleep(request.simulate.delay_ms / 1000.0)

        if not self.api_key:
            raise ProviderExecutionError(
                code="PROVIDER_API_ERROR",
                message="OPENAI_API_KEY is missing for provider=openai_compatible",
                failure_tag=FailureTag.PROVIDER_API_ERROR,
            )

        prompt = request.prompt or "Generate a concise ok response for workflow health check."
        body = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a helper for AIGC workflow provider connectivity checks.",
                },
                {
                    "role": "user",
                    "content": (
                        f"task_id={task_id}, step={step.step_name}, expected_count={step.expected_count}. "
                        f"Prompt: {prompt}"
                    ),
                },
            ],
            "max_tokens": 24,
            "temperature": 0,
        }
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        endpoint = f"{self.base_url}/chat/completions"

        try:
            async with httpx.AsyncClient(timeout=self.timeout_s) as client:
                response = await client.post(endpoint, headers=headers, json=body)
                response.raise_for_status()
                response_data = response.json()
        except httpx.TimeoutException as exc:
            raise ProviderExecutionError(
                code="PROVIDER_TIMEOUT",
                message=f"Provider timed out while executing step '{step.step_name}'",
                failure_tag=FailureTag.PROVIDER_TIMEOUT,
            ) from exc
        except httpx.HTTPStatusError as exc:
            detail = exc.response.text.strip()
            if len(detail) > 200:
                detail = f"{detail[:200]}..."
            raise ProviderExecutionError(
                code="PROVIDER_API_ERROR",
                message=f"Provider API error ({exc.response.status_code}): {detail or 'no detail'}",
                failure_tag=FailureTag.PROVIDER_API_ERROR,
            ) from exc
        except httpx.HTTPError as exc:
            raise ProviderExecutionError(
                code="PROVIDER_API_ERROR",
                message=f"Provider HTTP error: {exc}",
                failure_tag=FailureTag.PROVIDER_API_ERROR,
            ) from exc

        response_id = str(response_data.get("id", "chat_completion"))
        outputs = [
            GenerationResult(
                output_id=f"{step.step_name}_{idx + 1}",
                artifact_url=f"openai://{response_id}/{step.step_name}/{idx + 1}",
                metadata={
                    "provider": "openai_compatible",
                    "step_name": step.step_name,
                    "index": idx + 1,
                },
            )
            for idx in range(step.expected_count)
        ]
        return StepResult(
            step_name=step.step_name,
            status=StepStatus.COMPLETED,
            expected_count=step.expected_count,
            success_count=step.expected_count,
            failed_count=0,
            duration_ms=0,
            outputs=outputs,
            error=None,
        )
