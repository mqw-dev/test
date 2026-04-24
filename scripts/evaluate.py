from __future__ import annotations

import argparse
import json
from pathlib import Path
import statistics
import sys
from typing import Any

from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.main import app

CORE_SUITE = "core_valid"
GUARD_SUITE = "guard_invalid"


def _p95(values: list[int]) -> int:
    if not values:
        return 0
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, int(round((len(ordered) - 1) * 0.95))))
    return ordered[index]


def _suite_name(payload_file: Path, payload_dir: Path) -> str:
    relative = payload_file.relative_to(payload_dir)
    if len(relative.parts) > 1:
        return relative.parts[0]
    return CORE_SUITE


def _expected_http_for_suite(suite: str) -> int:
    return 400 if suite == GUARD_SUITE else 200


def _summarize_core(records: list[dict[str, Any]]) -> dict[str, Any]:
    total_runs = len(records)
    http_200 = [item for item in records if item["http_status"] == 200]
    completed = [item for item in http_200 if item["task_status"] == "completed"]
    failed = [item for item in http_200 if item["task_status"] == "failed"]
    latencies = [item["latency_ms"] for item in http_200]

    by_mode: dict[str, dict[str, Any]] = {}
    for item in http_200:
        mode = item["mode"] or "unknown"
        bucket = by_mode.setdefault(mode, {"total": 0, "completed": 0, "failed": 0, "latencies": []})
        bucket["total"] += 1
        if item["task_status"] == "completed":
            bucket["completed"] += 1
        elif item["task_status"] == "failed":
            bucket["failed"] += 1
        bucket["latencies"].append(item["latency_ms"])

    by_mode_metrics = {
        mode: {
            "total": stats["total"],
            "success_rate": round((stats["completed"] / stats["total"]) * 100, 2) if stats["total"] else 0.0,
            "fail_rate": round((stats["failed"] / stats["total"]) * 100, 2) if stats["total"] else 0.0,
            "p95_latency_ms": _p95(stats["latencies"]),
            "avg_latency_ms": round(statistics.mean(stats["latencies"]), 2) if stats["latencies"] else 0.0,
        }
        for mode, stats in by_mode.items()
    }

    return {
        "suite": CORE_SUITE,
        "total_runs": total_runs,
        "http_200_runs": len(http_200),
        "http_non_200_runs": total_runs - len(http_200),
        "success_rate": round((len(completed) / len(http_200)) * 100, 2) if http_200 else 0.0,
        "fail_rate": round((len(failed) / len(http_200)) * 100, 2) if http_200 else 0.0,
        "p95_latency_ms": _p95(latencies),
        "avg_latency_ms": round(statistics.mean(latencies), 2) if latencies else 0.0,
        "by_mode": by_mode_metrics,
    }


def _summarize_guard(records: list[dict[str, Any]]) -> dict[str, Any]:
    total_runs = len(records)
    http_400_count = sum(1 for item in records if item["http_status"] == 400)
    http_non_400_count = total_runs - http_400_count
    return {
        "suite": GUARD_SUITE,
        "total_runs": total_runs,
        "expected_http_status": 400,
        "http_400_rate": round((http_400_count / total_runs) * 100, 2) if total_runs else 0.0,
        "http_non_400_count": http_non_400_count,
    }


def _to_markdown(report: dict[str, Any], records: list[dict[str, Any]]) -> str:
    core = report["core_metrics"]
    guard = report["guard_metrics"]
    lines = [
        "# Eval Report",
        "",
        "## Core Metrics (`core_valid`)",
        f"- total_runs: {core['total_runs']}",
        f"- http_200_runs: {core['http_200_runs']}",
        f"- success_rate: {core['success_rate']}%",
        f"- fail_rate: {core['fail_rate']}%",
        f"- p95_latency_ms: {core['p95_latency_ms']}",
        "",
        "## Guard Metrics (`guard_invalid`)",
        f"- total_runs: {guard['total_runs']}",
        f"- expected_http_status: {guard['expected_http_status']}",
        f"- http_400_rate: {guard['http_400_rate']}%",
        f"- http_non_400_count: {guard['http_non_400_count']}",
        "",
        "## Core By Mode",
        "| mode | total | success_rate | fail_rate | p95_latency_ms | avg_latency_ms |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for mode, mode_stats in core["by_mode"].items():
        lines.append(
            f"| {mode} | {mode_stats['total']} | {mode_stats['success_rate']}% | "
            f"{mode_stats['fail_rate']}% | {mode_stats['p95_latency_ms']} | {mode_stats['avg_latency_ms']} |"
        )

    lines.extend(
        [
            "",
            "## Run Details",
            "| suite | case | run | expected_http | http_status | mode | task_status | latency_ms |",
            "| --- | --- | ---: | ---: | ---: | --- | --- | ---: |",
        ]
    )
    for item in records:
        lines.append(
            f"| {item['suite']} | {item['case']} | {item['run_index']} | {item['expected_http_status']} | "
            f"{item['http_status']} | {item['mode'] or 'n/a'} | {item['task_status'] or 'n/a'} | {item['latency_ms']} |"
        )
    return "\n".join(lines) + "\n"


def run_eval(payload_dir: Path, iterations: int, output_path: Path) -> dict[str, Any]:
    payload_files = sorted(payload_dir.rglob("*.json"))
    client = TestClient(app)
    records: list[dict[str, Any]] = []

    for payload_file in payload_files:
        suite = _suite_name(payload_file, payload_dir)
        expected_http = _expected_http_for_suite(suite)
        payload = json.loads(payload_file.read_text(encoding="utf-8-sig"))
        case = payload_file.stem
        for run_index in range(1, iterations + 1):
            response = client.post("/tasks", json=payload)
            body = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
            steps = body.get("steps", []) if isinstance(body, dict) else []
            latency_ms = sum(int(step.get("duration_ms", 0)) for step in steps if isinstance(step, dict))
            records.append(
                {
                    "suite": suite,
                    "case": case,
                    "run_index": run_index,
                    "expected_http_status": expected_http,
                    "http_status": response.status_code,
                    "mode": body.get("mode") if isinstance(body, dict) else None,
                    "task_status": body.get("status") if isinstance(body, dict) else None,
                    "latency_ms": latency_ms,
                    "task_id": body.get("task_id") if isinstance(body, dict) else None,
                }
            )

    core_records = [item for item in records if item["suite"] == CORE_SUITE]
    guard_records = [item for item in records if item["suite"] == GUARD_SUITE]

    report = {
        "payload_dir": str(payload_dir),
        "iterations": iterations,
        "total_runs": len(records),
        "core_metrics": _summarize_core(core_records),
        "guard_metrics": _summarize_guard(guard_records),
        "records": records,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    output_path.with_suffix(".md").write_text(_to_markdown(report, records), encoding="utf-8")
    return report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run evaluation matrix and output metrics report.")
    parser.add_argument(
        "--payload-dir",
        "--cases",
        dest="payload_dir",
        default=str(PROJECT_ROOT / "tests" / "eval_cases"),
        help="Directory containing eval payload json files.",
    )
    parser.add_argument(
        "--iterations",
        type=int,
        default=3,
        help="How many times each payload is executed.",
    )
    parser.add_argument(
        "--out",
        default=str(PROJECT_ROOT / "artifacts" / "eval_report.json"),
        help="Output JSON report path.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    report_data = run_eval(Path(args.payload_dir), max(1, args.iterations), Path(args.out))
    core = report_data["core_metrics"]
    guard = report_data["guard_metrics"]
    print("=== Eval Summary ===")
    print(
        f"total_runs={report_data['total_runs']} core_success_rate={core['success_rate']}% "
        f"core_fail_rate={core['fail_rate']}% core_p95_latency_ms={core['p95_latency_ms']}"
    )
    print(
        f"guard_total_runs={guard['total_runs']} guard_http_400_rate={guard['http_400_rate']}% "
        f"guard_http_non_400_count={guard['http_non_400_count']}"
    )
    print(f"JSON report: {args.out}")
    print(f"Markdown report: {Path(args.out).with_suffix('.md')}")
