# Provenance and Increment Statement

## Purpose

This document clarifies what was referenced, what was newly created, and how clean-room boundaries were preserved.

## References Used

- Public engineering patterns:
  - workflow routing
  - step orchestration
  - fail-fast control flow
  - API contract + payload replay testing
- Personal experience categories:
  - split vs merged execution decisions
  - count/status consistency concerns
  - regression replay workflows

## Original Additions in This Demo

- Explicit mode router and routing priority contract
- Step plan abstraction (`StepPlan`) and step execution result model (`StepResult`)
- Task-level aggregation contract (`TaskAggregate`) with invariant enforcement
- Simulation API (`fail_steps`, `failure_rate`, `delay_ms`, `seed`) for deterministic fault injection
- Regression runner that outputs machine-readable summary
- Interview-focused docs package (decisions, Q&A, casebook, one-pager)

## What Is Explicitly Not Reused

- No company source code
- No private prompts or internal templates
- No proprietary API schemas, endpoint paths, or field conventions
- No private test payloads, logs, URLs, or assets

## Positioning Statement

This repository is a clean-room portfolio artifact built from generic engineering patterns and independently written implementation.

