# Plan: export-expenses-csv

## Identity
- Class: FULL (spec.md, Route: financial records leave the device; user text enters a spreadsheet). Grill Me: skipped, defaults D1-D11 in spec.md are the decisions.
- Source: `5396033a291bfea34fa6a07af8cb2aad09926cc2`, tree clean apart from `specs/`.
- Acceptance: `specs/export-expenses-csv/goal.md` G1-G11 only (never root `goal.md`).
- Rule hashes: as recorded in spec.md "Rules (SHA-256)"; the planner had no shell and did not recompute them. A gate that finds a mismatch treats the plan as stale.
- Package: `.` (`pocket-ledger`), one `RULES.md` (root). Applied: CODE-01, CODE-02 (NOT MET, see spec), ARCH-01, ARCH-02, PKG-01..04, TST-01, TST-03, REV-02, REV-04, CLEAN-02.

## Source facts the plan rests on
- `Expense = { id; title; cents; createdAt }` (`src/expenses.ts:3`). List is newest first (`addExpense`, `src/expenses.ts:9`), and `App.tsx` renders `expenses` in that order (`App.tsx:37-38`), so list order = screen order (D5).
- `src/expenses.ts` imports AsyncStorage (`:1`); `src/money.ts` has no imports. `formatAmount` adds `€` (`src/money.ts:9`), so it is not reused for `amount_eur`.
- Screen state lives in `App.tsx`; `src/` modules do not import React/RN (RULES.md OBSERVED). Existing button pattern: `Pressable` + `accessibilityRole="button"` (`App.tsx:34`).
- Tests: Jest with `jest-expo`, AsyncStorage mocked in `jest.setup.js`; `__tests__/App.test.tsx` uses `@testing-library/react-native`.
- `expo-file-system@58.0.18` exists only nested under `node_modules/expo/node_modules/` (main entry exports `File`, `Paths`, `Directory`). It must not be imported until it is a declared top-level dependency. `expo-sharing` is absent.

## Decisions
1. **Pure CSV builder in a new `src/csv.ts`**: `export function expensesToCsv(list: Expense[]): string`. Uses `import type { Expense } from './expenses'` (type-only, erased, so no AsyncStorage/RN pulled in; satisfies G1). Private helpers in the same file:
   - amount from integer cents: `${Math.floor(c / 100)}.${String(c % 100).padStart(2, '0')}` (no float division; G2). Cents are non-negative integers (`parseAmount` only accepts `\d+`).
   - title cell: if first char is one of `= + - @ \t \r`, prefix `'` (G4); then if it contains `,` `"` `\r` `\n`, wrap in `"` and double inner `"` (G3). Order is guard first, then quote.
   - `date` cell is `createdAt` as stored (ISO, never contains a CSV special char) (G2/D3).
   - output: `'\uFEFF' + header + '\r\n' + rows.map(r => r + '\r\n').join('')` (G1).
   Not put in `src/expenses.ts` (keeps G1's "no RN import" checkable by file) or `src/money.ts` (CSV format is not money formatting).
2. **Expo calls inline in `App.tsx`** in one `async function onExport()`: check `Sharing.isAvailableAsync()`; if false, `Alert.alert` with a plain message and return. Else create/overwrite `pocket-ledger-expenses.csv` in the cache directory with `expensesToCsv(expenses)`, then `Sharing.shareAsync(uri, { mimeType: 'text/csv', UTI: 'public.comma-separated-values-text' })`. Wrap write+share in `try/catch`: `console.warn(error)` (error object only, never the list or CSV) and `Alert.alert` with a fixed message (no `error.message`, no path; G7). No separate service module: one call site, ~20 lines (Ponytail).
   - Exact API (new `File`/`Paths` vs another entry, overwrite option or delete-then-create, option names) is taken by the implementer from the installed packages' `.d.ts` after T1, not from memory (G10, CODE-02 deviation). Prefer the package's main entry; use a `/legacy` entry only if the main entry declares no write API, and say so in the handback.
3. **Button**: `{expenses.length > 0 && <Pressable accessibilityRole="button" onPress={onExport}><Text>Export CSV</Text></Pressable>}` placed after the Add button, reusing `styles.button`/`styles.buttonText` (G5). No new styles unless needed.
4. **Dependencies**: `npx expo install expo-file-system expo-sharing` (PKG-01, PKG-02: both are Expo modules). Both are native; PKG-04 means a development build is needed on device; Expo Go bundles both, so it may work there, but no device run is in scope.
5. **README.md** (new, minimal): a heading plus one line per new dependency (D11, G8). Existing dependencies' missing reasons stay a follow-up (REV-02).
6. **Saved data**: the stored list shape is unchanged; export is read-only over in-memory state. No migration.

## Planned paths (G11 allow-list)
`src/csv.ts` (new), `__tests__/csv.test.ts` (new), `App.tsx`, `__tests__/App.test.tsx`, `package.json`, `package-lock.json`, `README.md` (new). `app.json` only if `npx expo install` itself edits it (config plugin auto-add); the implementer reports it, never hand-edits it otherwise. No `ios/`/`android/` (ARCH-01).

## Testing approach
- `__tests__/csv.test.ts`: pure unit tests for G1-G4 written first and seen failing (TST-03).
- `__tests__/App.test.tsx`: `jest.mock('expo-file-system', factory)` and `jest.mock('expo-sharing', factory)` mirroring only the members `App.tsx` uses, typed against the real module types (no `any`, CODE-01). Covers G5 (button absent at zero, present at one), G6 (write called with file name in cache dir and exact CSV; existing-file case; share called with that URI, `text/csv`, the UTI), G7 (unavailable, write throws, share throws -> `Alert.alert` called with a message containing no path/stack; `console.warn` spied, called, and not given titles/CSV).
- Existing tests must stay green.

## Risks
- **API drift (high)**: docs unreadable; mitigated by reading installed `.d.ts` (G10). Reviewer checks call sites against them.
- **Mock divergence**: App tests pass against mocks, not the native module; G10 plus no device run are the accepted limits (goal "Not claimed").
- **Install side effects**: `npx expo install` may bump other packages or touch `app.json`; any change beyond the two deps is reported, not silently kept.
- **Formula guard alters data** (D7): intended; tested.

## Exclusions
Import, filters, web support, Expo Router migration (NAV-01 UNRESOLVED, no screen added), ESLint setup (TST-02 reported "not configured"), fixing the delete button's missing role or `saveExpenses` unhandled promise, README reasons for existing deps, commit/push/release.

## Ponytail receipt
- Asked: can this be fewer files? Yes: Expo calls stay in `App.tsx` (no service/hook), CSV helpers stay private in `src/csv.ts`, no new styles, no config.
- Rejected: CSV library (20 lines of code cover RFC 4180 here), `Share` text-only API (spec D1 chose a file), reusing `formatAmount` by stripping `€` (couples export to display text), a generic CSV writer for other types (one caller).
- Kept because required: a separate `src/csv.ts` (G1 needs a pure module), README (G8/PKG-03).
- Estimated diff: ~40 lines `src/csv.ts`, ~70 lines csv tests, ~30 lines `App.tsx`, ~90 lines App tests, ~8 lines README, plus `package.json`/lockfile churn.

## Gate briefs

### Tester brief
Run from repo root: `npm test`, `npm run typecheck` (TST-01: both exit 0). Report lint as "not configured", never passed. Map each of G1-G7 to at least one named test in `__tests__/csv.test.ts` or `__tests__/App.test.tsx`; flag any criterion without a test. Specifically confirm: BOM is the first char; CRLF after the last row; empty list output is exactly `\uFEFF` + header + `\r\n`; 5/350/123456 cents; a title with `"` and `,`; titles starting with each of `= + - @ \t \r`; a title that both needs the guard and quoting (e.g. `=a,b`); button absent with zero expenses; overwrite case; unavailable/write-throws/share-throws each alert and `console.warn` without expense data. Do not edit source to make tests pass.

### Reviewer brief
Verify against goal.md G1-G11 and this plan. Check: `src/csv.ts` has only a type-only import and no React/RN/Expo import (G1); no `any` (CODE-01); every `expo-file-system`/`expo-sharing` call in `App.tsx` and its mocks matches `node_modules/expo-file-system` and `node_modules/expo-sharing` `.d.ts` at the installed versions (G10); `package.json` versions match the lockfile and were produced by `npx expo install` (G8); README has one reason line per new dep; alert text contains no path, stack or `error.message`, and nothing logs titles, amounts or CSV (G7, baseline-security); `git status` shows only planned paths plus `specs/`, `.memory/`, `.spec-harness/`, nothing committed (G11, REV-02). Record CODE-02 as NOT MET (accepted deviation), lint as not configured, device behaviour as unverified. Out-of-scope findings become follow-ups, not edits.
