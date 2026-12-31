"""Small retry and stable SHA-256 hash primitives shared by job sources."""
from __future__ import annotations

import hashlib
import random
import time
from collections.abc import Callable
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime

MAX_ATTEMPTS = 3
BLOCK_PAUSE = 30.0  # After a 429 that does not say how long to wait.
MAX_PAUSE = 60.0  # A site asking for more than this is left for the next search.


class Blocked(RuntimeError):
    """The site refused; the source makes no other request in this search."""


def stable_hash(value: str) -> str:
    """Deterministic 16-char SHA-256 hex digest safe for cross-run job IDs."""
    return hashlib.sha256(str(value).encode("utf-8")).hexdigest()[:16]


def _asked_wait(response: object) -> float | None:
    """Seconds in ``Retry-After``, which is a number or a date (RFC 9110, 10.2.3)."""
    value = str((getattr(response, "headers", None) or {}).get("Retry-After") or "").strip()
    if value.isdecimal():
        return float(value)
    try:
        moment = parsedate_to_datetime(value)
    except ValueError:
        return None
    return max(0.0, (moment.replace(tzinfo=moment.tzinfo or UTC) - datetime.now(UTC)).total_seconds())


def _pause_before_retry(exc: Exception, attempt: int) -> float | None:
    """Seconds to wait before trying again, or None when another try would not help."""
    response = getattr(exc, "response", None)
    status = getattr(response, "status_code", None)
    if status in (401, 403):
        raise Blocked(f"HTTP {status}") from exc
    if status in (429, 503):
        asked = _asked_wait(response)
        if asked is None and status == 429:
            asked = BLOCK_PAUSE * attempt
        if asked is not None:
            if asked > MAX_PAUSE or attempt >= MAX_ATTEMPTS:
                raise Blocked(f"HTTP {status}") from exc
            return asked
    if status is not None and 400 <= status < 500 and status not in (408, 425):
        return None
    return attempt + random.random()  # noqa: S311


def retry_call[T](action: Callable[[], T], label: str, attempts: int = MAX_ATTEMPTS) -> T:
    """Retry a passing failure; wait when the site asks for it and stop when it refuses."""
    for attempt in range(1, attempts + 1):
        try:
            return action()
        except Exception as exc:
            pause = _pause_before_retry(exc, attempt)
            if pause is None or attempt == attempts:
                raise
            print(f"  [{label}] tentativa {attempt}/{attempts} falhou; nova tentativa em {pause:.0f} s...")
            time.sleep(pause)
    raise RuntimeError("unreachable")
