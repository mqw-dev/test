# Case Studies

## Case A: `normal_single`

Request shape:

- no strong split/merge signal

Expected behavior:

- route to `normal_single`
- one step `generate`
- straightforward counting

Why it matters:

- baseline path keeps simple requests simple

## Case B: `front_back_split`

Request shape:

- both `front_asset_url` and `back_asset_url` exist

Expected behavior:

- route to `front_back_split`
- execute fixed order `front -> back`
- fail-fast on critical step failure
- steps are visible in `GET /tasks/{task_id}`

Why it matters:

- one external task can require multiple ordered internal steps

## Case C: `model_bg_single_step`

Request shape:

- both `model_asset_url` and `background_asset_url` exist
- no front/back pair

Expected behavior:

- route to `model_bg_single_step`
- one combined step

Why it matters:

- multi-input is not always multi-step

## Case D: Counting Correctness

Expected behavior:

- task-level counters reflect actual step-level behavior
- no “looks completed” while counters disagree
- invariant is explicit and testable

Why it matters:

- this is workflow correctness, not model-quality correctness

## Case E: Payload-Based Regression

Expected behavior:

- replay payload templates without frontend dependency
- produce terminal summary and machine-readable JSON summary

Why it matters:

- reproducible testing and faster debugging loops

