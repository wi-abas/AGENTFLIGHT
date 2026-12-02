# Design: recording SENTINEL runs and Warden decisions

Status: **proposal**, nothing built. Open questions at the end are for Wissam.

## Problem

AGENTFLIGHT, Warden and SENTINEL each cover part of a tool call, but nothing connects
them yet:

| | Question it answers | When |
|---|---|---|
| SENTINEL | What does the model want to do? | during the run |
| Warden | Is this action allowed? | before each tool call |
| AGENTFLIGHT | What happened, and why did it go wrong? | during and after the run |

Today SENTINEL's `--log-file` writes one JSON line per tool call (time, tool, decision,
`ran`, `error`, `dry_run`, `action_hash`), and Warden keeps its own hash-chained audit log.
To see a whole run you read both and match rows by `action_hash` by hand.

AGENTFLIGHT's milestone 1 event model can't hold a SENTINEL run as it is now:

- There is no field for Warden's decision. `status` (`success`, `failed`, `timeout`,
  `pending`) describes the tool's result, so "Warden denied it, so it never ran" has
  nowhere to go.
- There is no `action_hash`, so an AGENTFLIGHT event can't point to Warden's audit row.
- The tests store tool arguments in `data` (`{"args": {"path": "x"}}`). SENTINEL never
  logs arguments or output, on purpose, and AGENTFLIGHT's redaction isn't planned until
  milestone 7.

## Approach

SENTINEL sends one event per tool call to AGENTFLIGHT, with the same content its run log
has today. The `action_hash` ties each event to Warden's audit row. AGENTFLIGHT shows the
run; Warden's audit log stays the record of what was decided.

### Event model: three optional fields

Added to `Event`, all optional, so other agents and the current tests are unaffected:

| Field | Values | Meaning |
|---|---|---|
| `decision` | `allow`, `deny`, `require_approval`, `not_asked`, `error` | Warden's answer, plus SENTINEL's two cases: refused before asking, and the check itself failed |
| `action_hash` | hex string | Warden's keyed fingerprint of the action; can't be turned back into the arguments |
| `ran` | bool | whether the tool function was actually called |

`ran` is kept separate from `decision` because they don't always match:
`require_approval` followed by a human yes runs, and `allow` in `--dry-run` doesn't.
`status` keeps its current meaning: the tool's result when it ran, and empty when it
didn't.

Validation adds: `decision` must be in its set; `action_hash` is a lowercase hex string;
`ran` is a real bool (not `1`, `"true"`); `ran=True` together with `decision` `deny`,
`not_asked` or `error` is rejected, because that combination means a tool ran when it
shouldn't have.

An approval needs no event type of its own for now. The tool call event records the
final `decision` (`require_approval`) and `ran`. The approval id and who approved it are
in Warden's audit log, found through `action_hash`.

### Privacy: no arguments from SENTINEL

SENTINEL keeps its rule: no arguments, no tool output, no Warden reason, no keys. Its
events leave `data` empty. `data` stays available to agents that choose to send more, so
the milestone 1 tests still apply, but AGENTFLIGHT must not depend on it being filled.

So the database is not a new place secrets can leak from SENTINEL runs while
AGENTFLIGHT's redaction (milestone 7) isn't built.

### How events get to AGENTFLIGHT

Milestone 2 (event collector) decides this. Two options, simplest first:

1. **Import the file.** `agentflight import run.jsonl --run-id ...` reads SENTINEL's
   existing `--log-file`. SENTINEL doesn't change. A run log line has no run id or agent
   name, so those come from the command line.
2. **Send live.** SENTINEL gets a `--flight-url`/SDK hook that sends each event as it
   happens. AGENTFLIGHT's events must never be able to block or change a tool call:
   if AGENTFLIGHT is down, SENTINEL carries on, the same way the run log works today.

Option 1 first; it tests the event model on real runs without touching SENTINEL.

### Replay goes through Warden

The replay engine (milestone 6) must not run a recorded tool call directly. Replaying
means sending the call through SENTINEL again, so Warden decides again under the
current policy. Without the arguments (see above), replay can also only show what
happened, not re-run it, unless an agent chose to store them.

## What it doesn't cover

- **Not a second audit log.** AGENTFLIGHT's SQLite file isn't hash-chained and can be
  edited. For "was this allowed, and who approved it", Warden's audit log (`warden audit
  verify`) is the answer; AGENTFLIGHT is for debugging.
- **`action_hash` lookup needs Warden's database.** AGENTFLIGHT can store the hash, but
  showing the matching audit row means reading Warden's `warden-audit.db` (or an API for
  it, which doesn't exist yet).

## Open questions for Wissam

1. Is this the intended relationship between the three projects?
2. Should SENTINEL's run log lines include a run id, so an import doesn't need one
   from the command line?
3. Is it fine to store `action_hash` outside Warden? It's keyed, so it reveals nothing
   without Warden's hash key, but it does make actions linkable across runs.
4. Should AGENTFLIGHT ever read Warden's audit database directly, or should Warden
   expose an API for that?
