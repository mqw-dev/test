# Changelog

All notable changes to this project will be documented in this file.

The format is inspired by Keep a Changelog and semantic versioning style.

## [1.1.2] - 2026-04-23

### Added

- Request compatibility alias `provider=real`, normalized to `openai_compatible`.
- Input validation error tag output for `HTTP 400`:
  - `failure_tag=input_invalid`
  - `code=INPUT_INVALID`
- `scripts/evaluate.py` now supports `--cases` as alias of `--payload-dir`.

### Changed

- Structured failure logs now emit both `failure_tag` and `error_code` for failed/fallback paths.
- Frontend API error formatting now surfaces status + detail + optional `failure_tag` and `code`.
- Demo script and README updated for alias/command/failure-tag consistency.

## [1.1.1] - 2026-04-22

### Added

- Evaluation case suites under `tests/eval_cases/`:
  - `core_valid` (HTTP 200 workflow scenarios)
  - `guard_invalid` (HTTP 400 guardrail scenarios)
- Demo walkthrough script (`docs/demo_script.md`) for 5-minute reproducible presentation.
- Baseline artifact workflow instructions and generated baseline files under `artifacts/`.

### Changed

- `scripts/evaluate.py` now reports dual metric blocks:
  - `core_metrics` (success/fail/latency/by_mode)
  - `guard_metrics` (HTTP 400 guardrail behavior)
- Structured logging now supports runtime switches:
  - `AIGC_JSON_LOG_STDOUT` (default `1`)
  - `AIGC_JSON_LOG_FILE` + optional `AIGC_JSON_LOG_FILE_PATH`
- Console now highlights `fallback_used=true` with explicit badge.
- CI now runs evaluation matrix and uploads eval report artifacts.

## [1.1.0] - 2026-04-22

### Added

- Provider field on task request (`mock` / `openai_compatible`) with safe fallback switch (`AIGC_FALLBACK_TO_MOCK`).
- Traceability fields in task response: `trace_id`, `provider_requested`, `provider_used`, `fallback_used`.
- Step-level `duration_ms` and error-level `failure_tag` for stronger observability.
- JSON structured logs for task/step lifecycle events.
- Evaluation script (`scripts/evaluate.py`) producing:
  - `artifacts/eval_report.json`
  - `artifacts/eval_report.md`
  - metrics: `success_rate`, `fail_rate`, `p95_latency_ms`, `by_mode`.

### Changed

- Orchestrator now supports provider adapter execution with optional fallback to mock provider.
- Fail-fast and forced-failure error tags standardized:
  - `forced_step_failure`
  - `fail_fast_skipped`
  - provider tags (`provider_timeout`, `provider_api_error`, `provider_fallback`).
- Console summary now shows trace/provider fields; errors panel shows `failure_tag`.

## [1.0.0] - 2026-04-21

### Added

- One-pager project narrative (`docs/project_story.md`)
- Resume-focused project bullets (`docs/resume_project_version.md`)
- Interview Q&A pack (20 questions) (`docs/interview_qna.md`)
- Failure casebook (`docs/failure_casebook.md`)
- Provenance and clean-room increment statement (`docs/provenance.md`)
- Risks and limits document (`docs/risks_and_limits.md`)
- API example assets (`examples/curl_examples.sh`, `examples/requests.http`, `examples/postman_collection.json`)
- CI workflow for tests + regression summary artifact (`.github/workflows/ci.yml`)
- Diagram assets in `docs/images/` (architecture + fail-fast sequence)

### Changed

- `docs/decisions.md` now includes rejected alternatives for each major decision.
- `README.md` upgraded to a portfolio-oriented, evidence-first structure.

### Notes

- If this directory is under a git repository, create release tag:
  - `git tag -a v1.0.0 -m "AIGC Workflow Demo v1.0.0"`
  - `git push origin v1.0.0`
