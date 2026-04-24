# Risks and Limits

## Current Limits

1. No persistent state store (in-memory only)
2. No background queue or worker scheduling
3. No authentication and rate limiting
4. No production observability backend (metrics/traces dashboard)
5. Real provider integration is optional and intentionally minimal (connectivity-oriented)

## Why These Limits Were Accepted

- Keep the portfolio artifact focused on workflow correctness and explainability.
- Preserve deterministic replay and clean-room safety.
- Avoid over-engineering before core routing/orchestration semantics are stable.

## Known Risks in Current Shape

1. Process restart loses tasks due to in-memory storage.
2. Single-process execution limits concurrency realism.
3. Mock generation may still over-simplify some real provider error surface.
4. Lack of auth means API is not safe for open internet deployment.

## Next-Step Evolution Path

1. Add optional JSON/SQLite persistence with migration-safe schema.
2. Move orchestration into async background worker execution.
3. Add structured request/task logs and trace identifiers.
4. Add lightweight auth and request throttling.
5. Harden openai-compatible adapter with retries/circuit breaker if moving toward production.
