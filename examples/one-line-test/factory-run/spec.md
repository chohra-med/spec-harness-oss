# Spec: export-expenses-csv

## Provenance
- Input: inline text, `input.md`, SHA-256 `064dc55bfb4f93d391701554950b019dd9b792cb04b739a657fcc9be6b1b535d`, 2026-12-20T13:53:11Z
- Source: `5396033a291bfea34fa6a07af8cb2aad09926cc2`, tree clean before the ticket; `git diff --binary HEAD` SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (empty)
- Package: `.` (`pocket-ledger`)

## Route
class: FULL (the router returned FULL with `confidence: low`; the orchestrator classified it FULL itself:
user's financial records leave the device and user-typed text enters a spreadsheet)
type: code. grill-me: skip (no owner available; defaults below). plan: opus. build: sonnet. test: haiku.
verify: opus. review: opus. finisher: the orchestrator (claude-sonnet-5-5; strong tier requested, not used).
load: AGENTS.md, CLAUDE.md, src/expenses.ts, src/money.ts, App.tsx

## Problem
The user cannot get their expenses out of the app.

## Decisions (recommended defaults; nobody was available to answer)
| # | Question | Default taken |
|---|---|---|
| D1 | Text share or real file? | A real `.csv` file written to the cache directory and opened in the system share sheet, with `expo-file-system` and `expo-sharing`, installed with `npx expo install` |
| D2 | Columns | header `date,title,amount_eur` |
| D3 | Date | the stored `createdAt` ISO 8601 UTC string, unchanged |
| D4 | Amount | decimal with a dot and two places, no currency symbol, built from integer cents |
| D5 | Order | the order on screen (newest first) |
| D6 | Format | RFC 4180 quoting, CRLF after every row including the last, UTF-8 with a leading BOM so spreadsheets read non-ASCII text |
| D7 | Formula injection | a title starting with `=`, `+`, `-`, `@`, tab or CR gets a leading `'`. This changes the exported text |
| D8 | File name | `pocket-ledger-expenses.csv`, overwritten on each export; it stays in the cache until the OS clears it |
| D9 | Button | "Export CSV", role button, shown only when there is at least one expense |
| D10 | Failure or sharing unavailable | `Alert.alert` with a plain message; `console.warn` of the error only, no expense data |
| D11 | Dependency reasons (Article 5, PKG-03) | create a minimal `README.md` with one line per new dependency |

## Acceptance criteria
See `goal.md`.

## Constraints and known deviations
- CODE-02 (read the versioned Expo docs first) is NOT MET: WebFetch and WebSearch were refused by the
  permission settings. Signatures are confirmed from the type declarations and source of the installed
  packages in `node_modules` instead, never from memory. This does not satisfy the rule.
- Lint (TST-02) is not configured. No ESLint is installed.
- NAV-01: no screen is added; no Expo Router migration.
- No device or simulator run is part of this ticket.

## Scope
In: CSV building, writing and sharing, one button, tests, the two dependencies, a minimal README.
Out: import, date filters, web support, fixing existing error handling or accessibility gaps.

## Authority
Owner is unavailable; the ticket says to take recommended defaults. Not authorized: commit, push, merge,
release, publish, any external write.

## Rules (SHA-256)
AGENTS.md e70e59cc65e676083ff7d663637a4a72e9a587095ce39404b4e6b15cbf55f860
constitution.md aa44be5a0e40639633a8eaac02530211e8b21ff9d784ddd029156a959c1b8e11
RULES.md dbfcff6c18894722f8053b915c24cd0bdf940ebfb417ef78ba448cc650c74fd7
baseline-security c483263576126c6f8bc5e24d9daf92d55827d7221464437407c9a239d8c13360
baseline-error-handling 0b273adfd538a0e71e3c107936aa99a4d43fec27808778091045ef65eb4305a3
baseline-accessibility 6109bffe1f8e01b59971849317d6fcb00dedfd68821bb38678934ece9095ce32
baseline-testing 4203be5fa2f1238e71fdbcc921f6e6d245a95e6f4facbfa79f40ece14461ac67
review lens: no items (eca3cb68…), so no lens.

## Role bindings
`.claude/agents/.init-synthesis.json`; `generate-agents --check`: PENDING on owner questions and policy rows
AGENTS-06/07, no stale or missing binding reported. Setup stays PENDING.
