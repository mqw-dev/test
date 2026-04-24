from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any

from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.main import app

PAYLOAD_DIR = PROJECT_ROOT / "tests" / "payloads"
SUMMARY_PATH = PROJECT_ROOT / "tests" / "regression_summary.json"


def expected_outcome(case_name: str) -> dict[str, Any]:
    if case_name == "invalid_request":
        return {"http_status": 400}
    if case_name in {"front_fail", "back_fail"}:
        return {"http_status": 200, "task_status": "failed"}
    return {"http_status": 200, "task_status": "completed"}


def run() -> dict[str, Any]:
    client = TestClient(app)
    cases = sorted(PAYLOAD_DIR.glob("*.json"))

    report_cases: list[dict[str, Any]] = []
    passed_count = 0

    for case_path in cases:
        case_name = case_path.stem
        payload = json.loads(case_path.read_text(encoding="utf-8"))
        expected = expected_outcome(case_name)

        response = client.post("/tasks", json=payload)
        actual_http_status = response.status_code

        task_status = None
        task_id = None
        if actual_http_status == 200:
            body = response.json()
            task_status = body.get("status")
            task_id = body.get("task_id")

            # Keep the flow replayable and explicit: submit then query.
            if task_id:
                status_response = client.get(f"/tasks/{task_id}")
                if status_response.status_code == 200:
                    task_status = status_response.json().get("status")

        passed = actual_http_status == expected["http_status"]
        if passed and "task_status" in expected:
            passed = task_status == expected["task_status"]

        if passed:
            passed_count += 1

        report_cases.append(
            {
                "case": case_name,
                "payload_file": str(case_path.relative_to(PROJECT_ROOT)),
                "expected": expected,
                "actual": {
                    "http_status": actual_http_status,
                    "task_status": task_status,
                    "task_id": task_id,
                },
                "passed": passed,
            }
        )

    summary = {
        "total_cases": len(report_cases),
        "passed_cases": passed_count,
        "failed_cases": len(report_cases) - passed_count,
        "pass_rate": round((passed_count / len(report_cases)) * 100, 2) if report_cases else 0.0,
        "cases": report_cases,
    }
    SUMMARY_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def print_terminal_report(summary: dict[str, Any]) -> None:
    print("=== Regression Summary ===")
    print(
        f"total={summary['total_cases']} "
        f"passed={summary['passed_cases']} "
        f"failed={summary['failed_cases']} "
        f"pass_rate={summary['pass_rate']}%"
    )
    print("")
    for item in summary["cases"]:
        flag = "PASS" if item["passed"] else "FAIL"
        print(
            f"[{flag}] {item['case']} | "
            f"http={item['actual']['http_status']} "
            f"task_status={item['actual']['task_status']}"
        )
    print("")
    print(f"machine-readable report: {SUMMARY_PATH}")


if __name__ == "__main__":
    summary_data = run()
    print_terminal_report(summary_data)
