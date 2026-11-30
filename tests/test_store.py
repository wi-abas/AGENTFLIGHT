from agentflight import EventStore, validate_event


def make(run, i, **kw):
    return validate_event({"run_id": run, "agent": "a", "event_type": "tool_call",
                           "tool": f"t{i}", "timestamp": f"2026-01-01T00:00:0{i}+00:00", **kw})


def test_roundtrip(tmp_path):
    s = EventStore(str(tmp_path / "t.db"))
    s.record(make("r1", 1, data={"args": {"path": "x"}}))
    [e] = s.get_run("r1")
    assert e.tool == "t1" and e.data == {"args": {"path": "x"}}


def test_history_ordered_and_isolated(tmp_path):
    s = EventStore(str(tmp_path / "t.db"))
    for i in (3, 1, 2):
        s.record(make("r1", i))
    s.record(make("r2", 1))
    assert [e.tool for e in s.get_run("r1")] == ["t1", "t2", "t3"]
    assert sorted(s.list_runs()) == ["r1", "r2"]


def test_persists_across_connections(tmp_path):
    p = str(tmp_path / "t.db")
    EventStore(p).record(make("r1", 1))
    assert len(EventStore(p).get_run("r1")) == 1
