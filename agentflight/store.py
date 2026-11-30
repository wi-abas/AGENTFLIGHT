"""SQLite persistence for events."""
import sqlite3

from .events import Event


class EventStore:
    def __init__(self, path: str = "agentflight.db"):
        self.conn = sqlite3.connect(path)
        # TODO: create an `events` table if it doesn't exist.
        #       Think about which columns you need and how to store `data` (hint: JSON).

    def record(self, event: Event) -> int:
        """Insert an event and return its row id."""
        raise NotImplementedError  # TODO

    def get_run(self, run_id: str) -> list[Event]:
        """Return all events for a run, oldest first."""
        raise NotImplementedError  # TODO

    def list_runs(self) -> list[str]:
        """Return the distinct run_ids that have been recorded."""
        raise NotImplementedError  # TODO
