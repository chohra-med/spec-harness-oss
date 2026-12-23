# Goal: export-expenses-csv

Source revision: `5396033a291bfea34fa6a07af8cb2aad09926cc2`. Accepts `spec.md` (hash recorded in gate files).

- [ ] G1. A pure function in `src/`, with no React, React Native or Expo import, turns `Expense[]` into CSV text: starts with U+FEFF, header `date,title,amount_eur`, one row per expense in list order, CRLF after every row; an empty list gives BOM + header + CRLF.
- [ ] G2. `date` is `createdAt` unchanged; `amount_eur` is exact two-place dot decimal from cents (5 -> `0.05`, 350 -> `3.50`, 123456 -> `1234.56`).
- [ ] G3. A title containing a comma, double quote, CR or LF is quoted, with inner quotes doubled.
- [ ] G4. A title starting with `=`, `+`, `-`, `@`, tab or CR is prefixed with `'` before quoting.
- [ ] G5. With at least one expense the screen shows an "Export CSV" button with role button; with none it does not.
- [ ] G6. Pressing it writes that CSV to `pocket-ledger-expenses.csv` in the cache directory (also when the file already exists) and opens the share sheet for that file with a CSV MIME type and iOS UTI.
- [ ] G7. If sharing is unavailable or writing or sharing throws, the user gets an alert with no stack trace or path; the error is not silently swallowed; no expense data is logged.
- [ ] G8. `expo-file-system` and `expo-sharing` are in `dependencies` at versions `npx expo install` chose, the lockfile agrees, and `README.md` gives a one-line reason for each.
- [ ] G9. `npm test` and `npm run typecheck` both exit 0, with tests covering G1 to G7.
- [ ] G10. Calls to the two Expo packages match the type declarations of the installed versions.
- [ ] G11. No tracked file outside the planned paths and `specs/`, `.memory/`, `.spec-harness/` changes; nothing is committed.

Not claimed: CODE-02 (docs not readable), lint (not configured), behaviour on a real device.
