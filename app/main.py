from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exception_handlers import http_exception_handler as default_http_exception_handler
from fastapi.responses import JSONResponse
from fastapi.responses import PlainTextResponse
from fastapi.staticfiles import StaticFiles

from app.orchestrator import Orchestrator
from app.router import build_step_plan, resolve_mode
from app.schemas import FailureTag, Task, TaskCreateRequest, TaskStatusResponse
from app.store import InMemoryTaskStore
from app.validator import validate_forced_mode_compatibility, validate_simulation_options

app = FastAPI(
    title="AIGC Workflow Demo",
    version="2.1.2",
    description="Clean-room workflow routing and orchestration demo",
)

project_root = Path(__file__).resolve().parents[1]
frontend_dist = project_root / "frontend" / "dist"

if frontend_dist.exists():
    app.mount("/console", StaticFiles(directory=frontend_dist, html=True), name="console")
else:

    @app.get("/console", include_in_schema=False)
    @app.get("/console/", include_in_schema=False)
    async def console_not_built() -> PlainTextResponse:
        return PlainTextResponse(
            "Frontend build not found. Run: cd frontend && npm install && npm run build",
            status_code=503,
        )

store = InMemoryTaskStore()
orchestrator = Orchestrator()


def _as_detail_message(detail: object) -> str:
    if isinstance(detail, str):
        return detail
    if isinstance(detail, dict):
        message = detail.get("message")
        if isinstance(message, str):
            return message
        inner = detail.get("detail")
        if isinstance(inner, str):
            return inner
    return str(detail)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    if exc.status_code == 400:
        return JSONResponse(
            status_code=400,
            content={
                "detail": _as_detail_message(exc.detail),
                "failure_tag": FailureTag.INPUT_INVALID.value,
                "code": "INPUT_INVALID",
            },
        )
    return await default_http_exception_handler(request, exc)


@app.post("/tasks", response_model=TaskStatusResponse)
async def create_task(request: TaskCreateRequest) -> TaskStatusResponse:
    validate_forced_mode_compatibility(request)

    mode = resolve_mode(request)
    step_plan = build_step_plan(mode, request)
    validate_simulation_options(request, step_plan)

    task = Task.build_new(request=request, mode=mode, step_plan=step_plan)
    store.create(task)

    executed_task = await orchestrator.execute(task)
    store.update(executed_task)
    return TaskStatusResponse.from_task(executed_task)


@app.get("/tasks/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: str) -> TaskStatusResponse:
    task = store.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"task_id '{task_id}' not found")
    return TaskStatusResponse.from_task(task)
