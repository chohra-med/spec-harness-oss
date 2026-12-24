# RFC 0015: resume a ticket at the first missing gate

Status: reference tools with tests. `/sdd`, the installer and the run state of RFC 0004 do not use them yet.

## Problem

The run state (`docs/RUN-STATE.md`) records review and test evidence. It has no place for the verifier, and it
does not bind a result to the role that wrote it. Three things can go wrong when a ticket stops and starts again:

- A restart skips a gate or runs the gates in the wrong order.
- A result from before a change still counts, for example after a fourth file joins the approved list.
- A reviewer's PASS is read as the tester's PASS.

## Decision

Five small modules in `bin/`, standard library only. They read; only `sh_record_gate.py` writes, and it writes
one file of its own.

| Module | What it does |
|---|---|
| `sh_gate_verdict.py` | Reads one gate result for one role. The record names its role, actor, attempt, candidate and approval. A different role or value gives `BINDING_MISMATCH`. Free text can say FAIL or hold a gate, but it never counts as a PASS. |
| `sh_candidate_identity.py` | Fingerprints the approved paths of one checkout: commit, index, worktree, new files and file modes, and the path list itself. The same paths in another order give the same fingerprint. |
| `sh_run_receipts.py` | Reads the saved state and every saved gate record again, then names the next gate: `verify` for MICRO; `test`, `verify`, `review` for LITE and FULL. |
| `sh_record_gate.py` | Adds one receipt, or closes the state, under a lock. It refuses when the state changed since the caller read it. |
| `sh_stage_sources.py` | Lists the files one stage has to read, with size and SHA-256: `commands/sdd.md` and the stage's own files. With `--compare` it checks a reported read list against that list and an outside dispatch pin. |

Rules:

- The approved packet is pinned from outside: the caller passes its SHA-256, and the dispatch pin for a stage.
  A report cannot supply its own pin, so two reports that agree with each other prove nothing.
- The implementer, the approver and each gate have different actor identifiers.
- The gate records are `gates/test.json`, `gates/verify.json` and `gates/review.json` in the packet. They are read
  again on every resume. A missing, linked, changed or failed record stops the run at the last saved state.
- `plan-review.json` is an observation. Its presence or absence never approves a plan.
- State version 1 and 2 return `needs-evidence`. Nothing is migrated.

## Boundaries

- The tools check shape and exact bytes. They cannot prove who really ran a role or that a person approved. The
  orchestrator still owns that.
- A complete state closes the receipts only. It allows no push, no pull request and no merge.
- `commands/sdd.md` stays mandatory for every stage, so the list is short but not small. No saving was measured.
- Not tried: a cold restart of a real ticket, and Linux.

## Before `/sdd` uses them

The gate roles have to write the JSON record beside their Markdown result. Then recover one real run per ticket
class, with one interrupted gate, and keep the version 1 reader for old runs.

## Try it

```sh
python3 -I bin/sh_stage_sources.py . verify
python3 -I bin/sh_candidate_identity.py . bin tests
bash tests/gate-receipts-fixtures.sh
```
