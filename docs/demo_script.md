# 5-Minute Demo Script

## Goal

Show four deterministic scenarios in the console:

1. normal success
2. split success
3. split fail-fast
4. real provider alias fallback to mock

## Setup (60s)

```bash
cd D:\code\aigc-workflow-demo
set AIGC_FALLBACK_TO_MOCK=1
set AIGC_JSON_LOG_STDOUT=1
set AIGC_JSON_LOG_FILE=1
uvicorn app.main:app --reload
```

Open:

- `http://127.0.0.1:8000/console`

## Scenario 1: normal success (45s)

1. Select template `normal`.
2. Keep `provider: "mock"`.
3. Submit task.
4. Show:
   - `mode=normal_single`
   - `status=completed`
   - `fallback_used=false`

## Scenario 2: split success (45s)

1. Select template `split-success`.
2. Submit task.
3. Show steps:
   - `front` success
   - `back` success

## Scenario 3: split fail-fast (75s)

1. Select template `split-fail-fast`.
2. Submit task.
3. Show:
   - `front` failed (`failure_tag=forced_step_failure`)
   - `back` skipped (`failure_tag=fail_fast_skipped`)
   - task status `failed`

## Scenario 4: provider fallback (90s)

1. In JSON editor, set:
   - `"provider": "real"`
   - keep a basic valid payload (for example `normal`).
2. Ensure local environment has no `OPENAI_API_KEY`.
3. Submit task.
4. Show:
   - `provider_requested=openai_compatible` (alias normalized)
   - `provider_used=mock`
   - `fallback_used=true`
   - `errors[]` includes `failure_tag=provider_fallback`

## Trace Review (45s)

Open trace file:

```bash
type artifacts\\task_trace.log
```

Show one `trace_id` appears across:

- `task_started`
- `step_finished`
- `task_finished`

## Optional QA Commands

```bash
python -m pytest -q
python tests/regression_runner.py
python scripts/evaluate.py --payload-dir tests/eval_cases --iterations 2
```
