# Architecture

## Goal

Provide a minimal, explainable workflow layer for AIGC generation requests:

- route request into a workflow mode
- select generation provider with safe fallback strategy
- execute ordered step plan
- maintain task-level and step-level state
- enforce counting invariants
- support reproducible regression payload replay

## Request Flow

```text
POST /tasks
  -> validator (forced mode and simulation checks)
  -> router (mode resolution)
  -> step planner
  -> orchestrator (execute step plan)
      -> provider adapter (`mock` / `openai_compatible`)
      -> optional fallback to `mock`
      -> structured logs (`trace_id`, step status, duration, failure_tag)
      -> evaluator (aggregate counters + invariant)
  -> in-memory store

GET /tasks/{task_id}
  -> in-memory store
  -> task + steps + aggregate
```

## Core Types

- `Task`: workflow execution unit
- `StepPlan`: planned step (`step_name`, `expected_count`, `critical`)
- `StepResult`: executed step result (`duration_ms` included)
- `TaskAggregate`: task-level counter summary with invariant flag
- `GenerationError`: includes `failure_tag` for error classification

## Routing Priority

When `mode=auto`, mode is resolved by strict priority:

1. `front_back_split` if both `front_asset_url` and `back_asset_url` exist
2. `model_bg_single_step` if both `model_asset_url` and `background_asset_url` exist
3. `normal_single` for all other cases

## Orchestration Rules

- `normal_single`: one step `generate`
- `front_back_split`: two ordered steps `front -> back`
- `model_bg_single_step`: one step `model_bg_single_step`

Fail-fast behavior:

- in `front_back_split`, if `front` fails, `back` is skipped
- skipped step is counted as failed outputs to keep accounting explicit

Provider behavior:

- request can set `provider=mock|openai_compatible`
- if `openai_compatible` fails and `AIGC_FALLBACK_TO_MOCK=1`, execution falls back to mock provider
- task response exposes `provider_requested`, `provider_used`, and `fallback_used`

## Counting Invariant

The system enforces:

- `expected_count = sum(step.expected_count)`
- `success_count + failed_count = expected_count`

If computed counters drift, evaluator reconciles to maintain invariant.
