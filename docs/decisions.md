# Design Decisions

## D1: Why fail-fast in `front_back_split`

Decision:

- If a critical step fails, stop downstream step execution and mark remaining expected outputs as failed/skipped.

Reason:

- Prevent ambiguous partial-success semantics.
- Keep interview explanation and system behavior consistent.

Tradeoff:

- Lower throughput in some recoverable scenarios.
- Better clarity and accounting correctness for demo goals.

Alternatives considered and rejected:

| Alternative | Why rejected in this demo |
| --- | --- |
| Continue `back` even if `front` fails | Produces ambiguous partial-success semantics and weak interview explainability. |
| Retry failed step automatically | Adds policy complexity and hides core workflow behavior this demo is meant to expose. |
| Mark task as completed with warnings | Violates the goal of explicit task-level accounting. |

## D2: Why explicit routing priority

Decision:

- In auto mode, `front+back` split has higher priority than `model+background` merge.

Reason:

- Ordered split workflow is a stronger semantic signal than merge.
- Avoid accidental routing drift when multiple conditions are present.

Alternatives considered and rejected:

| Alternative | Why rejected in this demo |
| --- | --- |
| Choose `model_bg_single_step` first | Can suppress front/back split behavior when both signals appear. |
| Random or heuristic tie-breakers | Hard to explain and hard to keep deterministic across environments. |
| Force client to always pass explicit mode | Less realistic for service-side routing in real integrations. |

## D3: Why step-level + task-level status

Decision:

- Return both task counters and detailed `steps[]` in API response.

Reason:

- Task-level fields are concise for dashboards.
- Step-level fields are required for debugging and interview storytelling.

Alternatives considered and rejected:

| Alternative | Why rejected in this demo |
| --- | --- |
| Return task-level status only | Insufficient for debugging fail-fast and split-step behavior. |
| Return step logs only | Poor API ergonomics for integrators that need high-level status first. |
| Provide separate endpoint for step details only | Adds complexity without meaningful value for v1 scope. |

## D4: Why mock generator with deterministic simulation

Decision:

- Keep generation mocked and controllable through `simulate` options.

Reason:

- Preserve clean-room boundary.
- Enable deterministic regression cases via `seed`.

Alternatives considered and rejected:

| Alternative | Why rejected in this demo |
| --- | --- |
| Integrate a real model API | Violates clean-room and reproducibility goals for public portfolio usage. |
| Fully random simulation without seed | Breaks replayability and weakens test credibility. |
| Hardcoded success/failure only | Too narrow to demonstrate rate-based failure and latency behaviors. |
