# Clean-Room Boundaries

## Scope

This demo is intentionally limited to generic workflow-layer engineering:

- mode routing
- step orchestration
- fail-fast semantics
- task-level and step-level counting
- payload-based regression replay

## Allowed

- Generic API and neutral field names
- Mock generation behavior
- Synthetic payloads and synthetic output URLs
- Public-safe docs and case descriptions

## Not Allowed

- Company source code
- Private prompt templates
- Internal API schema and endpoint details
- Proprietary data, logs, URLs, identifiers
- Any direct reuse of private naming conventions that can leak internals

## Rewrite Rules

1. No copy-paste from private code.
2. Abstract real work into category-level patterns.
3. Prefer generic naming over product-specific naming.
4. Use synthetic payloads only.

