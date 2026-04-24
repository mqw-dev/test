from __future__ import annotations

from datetime import datetime, timezone
import hashlib


def utc_now_iso() -> str:
    """Return current UTC time in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat()


def stable_hash_to_int(value: str) -> int:
    """Convert text into a stable positive integer hash."""
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()
    return int(digest[:16], 16)

