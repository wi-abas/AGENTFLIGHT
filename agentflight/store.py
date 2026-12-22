"""SQLite persistence for events."""
import sqlite3

from .events import Event


class EventStore:
    def __init__(self, path: str = "agentflight.db"):
        self.conn = sqlite3.connect(path)
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS events ("
            " id INTEGER PRIMARY KEY,"
            " run_id TEXT,"
            " agent TEXT,"
            " event_type TEXT,"
            " tool TEXT,"
            " status TEXT,"
            " duration_ms INTEGER,"
            " timestamp TEXT,"
            " data TEXT"
            ")"
        )

    def record(self, event: Event) -> int:
        """Insert an event and return its row id."""
        raise NotImplementedError  # TODO

    def get_run(self, run_id: str) -> list[Event]:
        """Return all events for a run, oldest first."""
        raise NotImplementedError  # TODO

    def list_runs(self) -> list[str]:
        """Return the distinct run_ids that have been recorded."""
        raise NotImplementedError  # TODO
