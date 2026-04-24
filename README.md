# AIGC Workflow Demo V2

Clean-room portfolio demo for AIGC workflow routing, step orchestration, fail-fast behavior, and payload-based regression validation.

## Why This Project Exists

This project focuses on workflow correctness around generation tasks, not model training:

- route requests into explicit workflow modes
- execute ordered step plans
- surface task-level and step-level status
- enforce count invariants
- replay payloads for deterministic regression

## Fast Evidence

- Project one-pager: [docs/project_story.md](docs/project_story.md)
- Design decisions: [docs/decisions.md](docs/decisions.md)
- Interview Q&A pack: [docs/interview_qna.md](docs/interview_qna.md)
- Failure casebook: [docs/failure_casebook.md](docs/failure_casebook.md)
- Regression machine-readable output: `tests/regression_summary.json`
- Eval machine-readable output: `artifacts/eval_report.json`

## Core Features

- `POST /tasks` with mode selection:
  - `auto`
  - `normal_single`
  - `front_back_split`
  - `model_bg_single_step`
- Provider controls:
  - `provider=mock` (default)
  - `provider=openai_compatible`
  - `provider=real` (request alias, normalized to `openai_compatible`)
  - `AIGC_FALLBACK_TO_MOCK=1` enables automatic fallback when provider call fails
- Simulation controls:
  - `fail_steps`
  - `delay_ms`
  - `failure_rate`
  - `seed`
- `GET /tasks/{task_id}` returns:
  - task counters (`expected_count`, `success_count`, `failed_count`)
  - traceability fields (`trace_id`, `provider_requested`, `provider_used`, `fallback_used`)
  - `steps[]` detail (`step_name`, `status`, `duration_ms`, `outputs`, `error.failure_tag`)
- Explicit routing priority:
  - `front+back` split first
  - then `model+background` single-step
  - else normal single
- Fail-fast behavior in split mode: `front -> back`
- Counting invariant: `expected = success + failed`

## Diagram Evidence

![Architecture](docs/images/architecture.png)
![Fail-fast Sequence](docs/images/sequence_front_back_failfast.png)

## Frontend Console (Interview Demo)

A presentation-friendly console UI is available to replace Swagger in live demos:

- Tech stack: Vite + React + TypeScript
- Path after build: `http://127.0.0.1:8000/console`
- Purpose: task submission, status summary, steps timeline, error visualization

Frontend source directory: `frontend/`

## Quick Start

Install dependencies:

```bash
pip install -r requirements.txt
```

Backend start:

```bash
uvicorn app.main:app --reload
```

Frontend development mode (with proxy to FastAPI):

```bash
cd frontend
npm install
npm run dev
```

Frontend build for backend-hosted console:

```bash
cd frontend
npm run build
```

Open interactive docs:

`http://127.0.0.1:8000/docs`

Open built console page:

`http://127.0.0.1:8000/console`

Run tests:

```bash
python -m pytest -q
python tests/regression_runner.py
python scripts/evaluate.py --payload-dir tests/eval_cases --iterations 3
```

## Evaluation Methodology

Evaluation payloads are split into two suites:

- `tests/eval_cases/core_valid`: expected `HTTP 200` workflow runs (main quality metrics).
- `tests/eval_cases/guard_invalid`: expected `HTTP 400` guardrail checks (input and validation safety metrics).

`scripts/evaluate.py` outputs two metric blocks:

- `core_metrics`: `success_rate`, `fail_rate`, `p95_latency_ms`, and `by_mode`.
- `guard_metrics`: `http_400_rate`, `http_non_400_count`.

This prevents invalid-request guardrail cases from diluting primary workflow success metrics.

## Failure Tag Table

| failure_tag | Meaning |
| --- | --- |
| `input_invalid` | Input validation failure (`HTTP 400`) for request/body constraints. |
| `forced_step_failure` | Step was intentionally failed via `simulate.fail_steps`. |
| `fail_fast_skipped` | Downstream step skipped due to fail-fast after critical failure. |
| `provider_timeout` | Provider request timed out. |
| `provider_api_error` | Provider request failed with API/HTTP error. |
| `provider_fallback` | Real provider failed and execution fell back to mock provider. |
| `random_failure` | Random failure under `simulate.failure_rate`. |

## Baseline vs Current

Freeze baseline artifacts:

```bash
python tests/regression_runner.py
copy tests\\regression_summary.json artifacts\\baseline_regression.json
python scripts/evaluate.py --payload-dir tests/eval_cases --iterations 2 --out artifacts/baseline_eval_report.json
```

Run current check:

```bash
python tests/regression_runner.py
python scripts/evaluate.py --payload-dir tests/eval_cases --iterations 2 --out artifacts/eval_report.json
```

Compare:

- `artifacts/baseline_regression.json` vs `tests/regression_summary.json`
- `artifacts/baseline_eval_report.json` vs `artifacts/eval_report.json`

`scripts/evaluate.py` also accepts `--cases` as a backward-compatible alias of `--payload-dir`.

## API Example Assets

See [examples/README.md](examples/README.md):

- `examples/curl_examples.sh`
- `examples/requests.http`
- `examples/postman_collection.json`

## CI

Minimal CI workflow is included:

- `.github/workflows/ci.yml`
- runs `pytest` + `regression_runner` + `evaluate.py`
- uploads `regression_summary.json` and eval report artifacts

## Internship Evidence -> General Engineering Capability Matrix

| Internship evidence category | Abstracted capability shown in this demo | Repo evidence |
| --- | --- | --- |
| split/merge execution decisions | mode-based workflow orchestration | `app/router.py`, `app/orchestrator.py` |
| front/back ordered behavior | deterministic ordered step plan | `front_back_split` mode + fail-fast tests |
| status and counting corrections | task aggregation and invariant enforcement | `app/evaluator.py`, `tests/test_orchestrator.py` |
| template payload replay | reproducible regression workflow | `tests/payloads/*`, `tests/regression_runner.py` |
| failure reasoning and communication | explicit error surfaces and casebook | `docs/failure_casebook.md`, `docs/interview_qna.md` |

## Documentation Index

- Architecture: [docs/architecture.md](docs/architecture.md)
- Clean-room boundaries: [docs/boundaries.md](docs/boundaries.md)
- Case studies: [docs/case_studies.md](docs/case_studies.md)
- Decisions and alternatives: [docs/decisions.md](docs/decisions.md)
- One-pager narrative: [docs/project_story.md](docs/project_story.md)
- Resume version: [docs/resume_project_version.md](docs/resume_project_version.md)
- Interview Q&A: [docs/interview_qna.md](docs/interview_qna.md)
- Failure casebook: [docs/failure_casebook.md](docs/failure_casebook.md)
- Provenance statement: [docs/provenance.md](docs/provenance.md)
- Risks and limits: [docs/risks_and_limits.md](docs/risks_and_limits.md)
- Frontend console guide: [docs/frontend_console.md](docs/frontend_console.md)
- Demo script: [docs/demo_script.md](docs/demo_script.md)

## Clean-Room Positioning

This repository is independently written and public-safe.  
It does not include company source code, private prompt assets, private schemas, or proprietary data.

## Versioning

- Current version: `1.1.2` (`VERSION`)
- Changelog: [CHANGELOG.md](CHANGELOG.md)
- Release tag instruction is documented in changelog notes.
