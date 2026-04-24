# Failure Casebook

This casebook captures failure scenarios as engineering evidence: trigger, root cause, resolution, and regression protection.

## Case 1: Front step forced failure in split mode

- Trigger: payload `tests/payloads/front_fail.json`
- Symptom: task ends in `failed`, `front` is `failed`, `back` is `skipped`
- Root cause category: critical-step failure in ordered split workflow
- Resolution: fail-fast applied, downstream step skipped with explicit error code
- Regression guard: covered in orchestrator test and regression runner

## Case 2: Back step failure after front success

- Trigger: payload `tests/payloads/back_fail.json`
- Symptom: `front` completes, `back` fails, task is `failed`
- Root cause category: downstream critical-step execution failure
- Resolution: keep completed `front` outputs, mark task failed, preserve count integrity
- Regression guard: dedicated orchestrator test and payload replay

## Case 3: Forced incompatible mode request

- Trigger: `mode=front_back_split` with only `front_asset_url` provided
- Symptom: `POST /tasks` returns HTTP 400 validation error
- Root cause category: mode-input incompatibility
- Resolution: request validator rejects unsupported forced mode combination
- Regression guard: API validation test

## Case 4: Count drift risk under partial failures

- Trigger: random failures in `normal_single` with `failure_rate`
- Symptom risk: `success + failed` could drift from `expected`
- Root cause category: aggregation inconsistency risk
- Resolution: evaluator reconciles and enforces counting invariant
- Regression guard: deterministic invariant test with seeded random failures

## Case 5: Unknown step in `simulate.fail_steps`

- Trigger: step name not present in computed step plan
- Symptom: request should fail before orchestration
- Root cause category: invalid simulation configuration
- Resolution: simulation validator checks step name set and rejects unknown names
- Regression guard: validation path in API tests (extendable as separate test case)

## Case 6: Non-replayable behavior risk

- Trigger risk: random simulation without deterministic seed
- Symptom risk: hard-to-compare regression runs
- Root cause category: nondeterministic test behavior
- Resolution: support `seed` and stable hash-based per-step random stream
- Regression guard: regression runner with fixed payload set

