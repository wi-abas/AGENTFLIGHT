import pytest
from agentflight import validate_event, ValidationError

GOOD = {"run_id": "run_001", "agent": "research_agent", "event_type": "tool_call",
        "tool": "read_file", "status": "success", "duration_ms": 120}


def test_valid_event():
    e = validate_event(GOOD)
    assert e.run_id == "run_001" and e.tool == "read_file" and e.duration_ms == 120
    assert e.timestamp


@pytest.mark.parametrize("missing", ["run_id", "agent", "event_type"])
def test_missing_required(missing):
    raw = {k: v for k, v in GOOD.items() if k != missing}
    with pytest.raises(ValidationError):
        validate_event(raw)


@pytest.mark.parametrize("field,value", [
    ("event_type", "dance"), ("status", "maybe"), ("duration_ms", -5), ("duration_ms", "fast"),
])
def test_bad_values(field, value):
    with pytest.raises(ValidationError):
        validate_event({**GOOD, field: value})


def test_tool_call_needs_tool():
    raw = {k: v for k, v in GOOD.items() if k != "tool"}
    with pytest.raises(ValidationError):
        validate_event(raw)


def test_non_tool_event_without_tool_ok():
    e = validate_event({"run_id": "r", "agent": "a", "event_type": "run_start"})
    assert e.tool is None
