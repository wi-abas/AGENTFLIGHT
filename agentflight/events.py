"""Event model and validation."""
from dataclasses import dataclass, field, fields
from datetime import datetime, timezone

EVENT_TYPES = {"run_start", "run_end", "tool_call", "llm_call", "error"}
STATUSES = {"success", "failed", "timeout", "pending"}
REQUIRED = ("run_id", "agent", "event_type")


class ValidationError(ValueError):
    """Raised when an event is malformed."""


@dataclass
class Event:
    run_id: str
    agent: str
    event_type: str
    tool: str | None = None
    status: str | None = None
    duration_ms: int | None = None
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    data: dict = field(default_factory=dict)
ALLOWED = {f.name for f in fields(Event)}

def validate_event(raw: dict) -> Event:
    """Turn a raw dict into a validated Event.

    Rules (see tests/test_events.py):
      - all REQUIRED fields are present and non-empty strings
      - event_type is in EVENT_TYPES
      - status, if given, is in STATUSES
      - tool_call events must have a `tool`
      - duration_ms, if given, is a non-negative int
    """
    for key in raw:
        if key not in ALLOWED:
            raise ValidationError(f"unknown field: {key}")
    for field in REQUIRED:
        if field not in raw or not isinstance(raw[field], str) or raw[field] == "":
            raise ValidationError(f"must be non-empty text: {field}")
    if raw["event_type"] not in EVENT_TYPES:
        raise ValidationError(f"unknown event_type: {raw['event_type']}")
    if "status" in raw and raw["status"] not in STATUSES:
        raise ValidationError(f"unknown status: {raw['status']}")
    if raw["event_type"] == "tool_call" and "tool" not in raw:
        raise ValidationError(f"tool_call events need a tool")
    if "duration_ms" in raw:
        value = raw["duration_ms"]
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValidationError("duration_ms must be a whole number")
        if value < 0:
            raise ValidationError("duration_ms can't be negative")
    return Event(**raw)
