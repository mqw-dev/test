# Resume Version (Paste-Ready)

- Built a clean-room FastAPI workflow middleware demo for AIGC task routing, step orchestration, and deterministic regression replay.
- Designed a mode router with explicit priority (`front_back_split` > `model_bg_single_step` > `normal_single`) to prevent ambiguous execution paths.
- Implemented ordered split execution (`front -> back`) with fail-fast semantics and step-level visibility in API outputs.
- Defined and enforced task accounting invariant (`expected_count = success_count + failed_count`) through a dedicated aggregation layer.
- Added simulation controls (`fail_steps`, `failure_rate`, `delay_ms`, `seed`) to reproduce failures and latency behavior without private model dependencies.
- Built a payload-based regression runner that outputs both terminal summary and machine-readable JSON evidence for repeatable verification.
- Wrote API, router, and orchestrator tests covering routing precedence, status transitions, fail-fast behavior, and counting correctness.
- Produced clean-room documentation package (architecture, boundaries, decisions, case studies, Q&A) for interview-ready explanation and traceable evidence.

