# Tasks: export-expenses-csv

Plan: `specs/export-expenses-csv/plan.md`. Goal: `specs/export-expenses-csv/goal.md`. Source `5396033`.
Authorization for every task: edit only the listed paths; no commit, push, release or external write; no `ios/`/`android/`. Verdicts belong to the gates, not this list.

## T1. Install the two Expo modules
- Paths: `package.json`, `package-lock.json` (`app.json` only if the install command edits it; report it).
- Do: `npx expo install expo-file-system expo-sharing`. Then read `node_modules/expo-file-system/package.json` + its `types` entry and `node_modules/expo-sharing/build/*.d.ts`; write in the handback the exact signatures to be used (cache dir, file create/overwrite/write, `isAvailableAsync`, `shareAsync` options incl. `mimeType`, `UTI`).
- Goal: G8 (deps half), G10 (source of signatures).
- Check: `npm ls expo-file-system expo-sharing` exits 0 and both are top-level; `git diff --stat` shows no other unexpected package changes.
- Depends: none.

## T2. CSV builder, test first
- Paths: `__tests__/csv.test.ts` (new), `src/csv.ts` (new).
- Do: write tests for G1-G4 (cases listed in plan Tester brief), run and see them fail, then implement `expensesToCsv(list: Expense[]): string` per plan Decision 1 with `import type { Expense } from './expenses'`.
- Goal: G1, G2, G3, G4.
- Check: `npx jest __tests__/csv.test.ts` exits 0; `npm run typecheck` exits 0.
- Depends: none (can run parallel to T1).

## T3. Export button and share flow, test first
- Paths: `__tests__/App.test.tsx`, `App.tsx`.
- Do: add `jest.mock` factories for `expo-file-system` and `expo-sharing` typed from the installed types; add tests for G5, G6 (incl. file already exists), G7 (unavailable, write throws, share throws; spy `Alert.alert` and `console.warn`). See them fail. Then add `onExport` and the conditional "Export CSV" `Pressable` per plan Decisions 2-3, using only the signatures recorded in T1.
- Goal: G5, G6, G7, G10.
- Check: `npx jest __tests__/App.test.tsx` exits 0; `npm run typecheck` exits 0.
- Depends: T1, T2.

## T4. README with dependency reasons
- Paths: `README.md` (new).
- Do: a heading and one line each: why `expo-file-system` (write the CSV file to cache) and why `expo-sharing` (open the system share sheet for it). Nothing else.
- Goal: G8 (README half).
- Check: `grep -c -E 'expo-file-system|expo-sharing' README.md` reports 2 lines.
- Depends: T1.

## T5. Whole-ticket check
- Paths: none edited.
- Do: run the full suite and typecheck; list changed files.
- Goal: G9, G11.
- Check: `npm test` exits 0; `npm run typecheck` exits 0; `git status --porcelain` shows only plan paths plus `specs/`, `.memory/`, `.spec-harness/`; `git log -1 --format=%H` is still `5396033a291bfea34fa6a07af8cb2aad09926cc2`. Report lint as not configured.
- Depends: T1-T4.

## T6 (correction round 1, review finding N1)
Ignore an Export press while an export is running (in-flight ref in `App.tsx`, released in `finally`). Test first in `__tests__/App.test.tsx`: two presses with the share still pending give one share call and no alert; a press after it settles exports again. Check: `npm test`, `npm run typecheck`. Criteria: G6, G7.
