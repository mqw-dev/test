# Interview Q&A (20 High-Frequency Questions)

## 1) What problem does this project solve?
It solves workflow-layer correctness: routing, ordered orchestration, fail-fast semantics, and counter integrity around generation tasks.

## 2) Why not call the model directly from the API?
Direct calls hide workflow semantics. The middleware layer makes routing, step state, and failure outcomes explicit and testable.

## 3) Why do you need multiple modes?
Different inputs imply different workflow semantics. A front/back pair is an ordered split workflow; model/background can still be single-step.

## 4) Why is routing priority explicit?
To avoid ambiguous behavior when multiple conditions exist. Deterministic routing is easier to debug, test, and explain.

## 5) Why fail-fast for split mode?
Because continuing after a critical step failure can create misleading partial success and unclear task semantics.

## 6) Why return both task-level and step-level status?
Task-level fields are integration-friendly; step-level fields are required for debugging and interview-grade explainability.

## 7) What counting invariant do you enforce?
`expected_count = success_count + failed_count`.

## 8) How do you verify the invariant?
An aggregation layer computes totals from step results and reconciles drift before final status is emitted.

## 9) Why is this still a clean-room project?
It uses mock generation, synthetic payloads, and generic schemas. No private code, prompts, assets, or internal APIs are included.

## 10) How do you prove this is reproducible?
Payload templates plus deterministic simulation (`seed`) and a regression summary JSON provide repeatable evidence.

## 11) What does `simulate.fail_steps` give you?
Step-targeted fault injection to validate fail-fast and status transitions without changing production logic.

## 12) Why include `failure_rate` and `delay_ms`?
They let us model reliability and latency behavior to test workflow robustness, not just happy-path execution.

## 13) Why no real model integration yet?
The objective is workflow engineering. Real model integration is intentionally deferred to preserve clean-room and deterministic testing.

## 14) Why no persistent DB in v1?
Scope control. In-memory storage keeps the design focused; persistence is a clear next-step extension.

## 15) What are the strongest tests in this repo?
Routing precedence, split fail-fast behavior, and count invariant checks under deterministic/random failure simulation.

## 16) What evidence do you show in interviews?
API docs run, payload replay, regression summary JSON, design decisions, and failure casebook.

## 17) What tradeoff did you consciously make?
Chosen clarity over completeness: no queue and no retries in v1, to keep semantics explicit and explainable.

## 18) How would you extend this to production?
Add persistence, async background workers, structured logging/tracing, retry policy, and auth/rate limiting.

## 19) What is your personal contribution signal?
Converting real workflow pain points into explicit, testable abstractions rather than building a generic AI template app.

## 20) What is the current boundary of this demo?
It demonstrates workflow correctness and verification, not model quality optimization or full platform operations.

