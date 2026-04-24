# Frontend Console Guide

## Purpose

The frontend console replaces Swagger as a presentation-first demo surface for interviews and README screenshots.

It is intentionally lightweight:

- single-page only
- Vite + React + TypeScript
- React hooks state management only
- CSS Modules styling

## Console Sections

1. Header
- project title and short description
- backend connectivity status via `GET /openapi.json`

2. Template Panel
- `normal`
- `split-success`
- `split-fail-fast`
- one-click payload prefill

3. Request JSON Editor
- edit payload directly
- format JSON
- reset to selected template
- submit task

4. Task Summary
- `task_id`
- `trace_id`
- `mode`
- `provider_requested`
- `provider_used`
- `fallback_used`
- fallback badge when `fallback_used=true`
- `status`
- `expected / success / failed`

5. Execution Steps Timeline
- rendered from `steps[]`
- shows step name, status, counters, `duration_ms`, outputs, and step error if present

6. Error Panel
- request errors (submit/polling/network)
- workflow errors from `errors[]` including `failure_tag`

7. Raw Response Panel
- collapsible full JSON response
- copy JSON button for interview demos

## Polling Behavior

- `POST /tasks` is called on submit.
- If returned status is terminal (`completed` or `failed`), polling stops immediately.
- Otherwise, poll `GET /tasks/{task_id}` every ~1200ms.
- Polling stops on:
  - terminal state
  - timeout (45s)
  - component unmount
- Implemented with `setInterval + clearInterval + AbortController` to avoid request storms.

## Local Development (Dual Mode)

### Frontend dev mode

```bash
cd frontend
npm install
npm run dev
```

Vite proxy forwards:

- `/tasks`
- `/openapi.json`

to `http://127.0.0.1:8000`.

### Backend + built console mode

```bash
cd frontend
npm run build
cd ..
uvicorn app.main:app --reload
```

Then open:

- `http://127.0.0.1:8000/console`
- `http://127.0.0.1:8000/docs` (optional API docs)

## Screenshot Note

Screenshot export is intentionally not implemented as code feature.  
Use manual system screenshot tools to keep frontend logic minimal and focused.
