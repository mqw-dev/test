from __future__ import annotations

import json
import logging
import os
from pathlib import Path
import time
from typing import Any


LOGGER_NAME = "aigc_workflow"


def _env_flag(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() not in {"0", "false", "no", "off"}


def _trace_log_path() -> Path:
    custom = os.getenv("AIGC_JSON_LOG_FILE_PATH")
    if custom and custom.strip():
        return Path(custom).expanduser().resolve()
    project_root = Path(__file__).resolve().parents[1]
    return project_root / "artifacts" / "task_trace.log"


def _get_logger() -> logging.Logger:
    logger = logging.getLogger(LOGGER_NAME)
    if not logger.handlers:
        formatter = logging.Formatter("%(message)s")
        if _env_flag("AIGC_JSON_LOG_STDOUT", True):
            stream_handler = logging.StreamHandler()
            stream_handler.setFormatter(formatter)
            logger.addHandler(stream_handler)

        if _env_flag("AIGC_JSON_LOG_FILE", False):
            log_path = _trace_log_path()
            log_path.parent.mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(log_path, encoding="utf-8")
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    return logger


def now_ms() -> int:
    return int(time.perf_counter() * 1000)


def log_event(event: str, **fields: Any) -> None:
    payload: dict[str, Any] = {"event": event}
    payload.update(fields)
    serializable = {
        key: (str(value.value) if hasattr(value, "value") else value)
        for key, value in payload.items()
    }
    _get_logger().info(json.dumps(serializable, ensure_ascii=False))
