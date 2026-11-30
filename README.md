# AGENTFLIGHT

The flight recorder for AI agents: record, inspect, debug and replay agent runs.
Local-first. Secrets are redacted by default.

## Milestone 1: Execution recorder
Accept an agent event, validate it, store it in SQLite, and retrieve a run's full history.

    pip install -e ".[dev]"
    pytest

Your job: make every test in `tests/` pass by filling in the `TODO`s in `agentflight/`.
Don't edit the tests. If you think a test is wrong, write down why in `DECISIONS.md`.

## Roadmap
1. Trace recorder (this milestone)
2. Agent event collector (SDK/HTTP)
3. Persistent execution history
4. Testing and error handling
5. FastAPI and a local dashboard
6. Replay engine
7. Redaction and safe storage
