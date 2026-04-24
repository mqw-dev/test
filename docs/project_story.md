# Project Story (One-Pager)

## 30-Second Pitch

This project is a clean-room AIGC workflow middleware demo.  
It shows how one API request can be routed and orchestrated into different execution modes, with explicit fail-fast behavior and auditable counting invariants.

## Problem

In image-generation applications, model quality is not the only risk.  
Workflow behavior can fail in subtle ways:

- one task hides multiple internal steps
- step failures are not reflected in task status
- count reporting looks successful but is mathematically wrong
- regressions are hard to replay without a frontend

## Solution

The demo introduces a small but explicit workflow layer:

- route requests by priority (`front_back_split` > `model_bg_single_step` > `normal_single`)
- execute an ordered step plan
- apply fail-fast for critical split steps
- expose both task-level and step-level status in API responses
- enforce counting invariant: `expected_count = success_count + failed_count`
- run payload-based regression with deterministic simulation (`seed`)

## Tradeoffs

- Uses a mock generator to preserve clean-room safety and deterministic replay.
- Chooses clarity over production complexity (no queue, no DB, no auth in v1).
- Uses explicit fail-fast instead of recovery/retry to keep semantics unambiguous.

## Result

- Unit tests validate routing, fail-fast, and counting invariants.
- Regression matrix covers baseline and failure cases.
- Machine-readable summary (`tests/regression_summary.json`) is generated for reproducible evidence.

## Boundaries

Out of scope for this portfolio-focused version:

- real model API integration
- distributed worker system
- persistent database and long-term task retention
- observability stack (metrics backend, tracing backend, alerting)

