# Engineering decisions

Record each decision you make: what you chose, which alternatives you considered, and why.

## 001 - SQLite for storage

Local-first, zero setup, and it ships with Python.

## 002 - Record SENTINEL runs and Warden decisions (proposed)

Add three optional fields to `Event`: `decision` (Warden's answer), `action_hash` (links
to Warden's audit row) and `ran` (whether the tool actually ran). SENTINEL's events carry
no arguments or output.
Alternatives: put the decision into `status` (mixes "what Warden said" with "what the tool
did"); store arguments in `data` (SENTINEL deliberately never logs them, and redaction
isn't built until milestone 7).
Why: so a run can be read in one place, and each event can be checked against Warden's
audit log, which stays the record of what was decided.
Details and open questions: docs/design/warden-sentinel.md

## 003 - Reject unknown fields

An event with a field that Event doesn't have (like "colour") is rejected with a
ValidationError. Alternative: silently drop unknown fields. Rejecting is safer for a
recorder: a typo like "staus" would otherwise disappear without anyone noticing.
