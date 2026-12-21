# Commands and skills

Moved from the README so the front page stays short. Content unchanged except that the table is a list, which reads on a phone.


- [`install`](../bin/sh-install.sh): Add/refresh the system in any repo. One entry point for **both** "start new" (`new`) and "integrate into existing" (`integrate`). Idempotent.
- [`/sdd`](../commands/sdd.md): Shared entry for project initialization and ticket-text/reference execution. Runs only in a capable client; the shell route stays PENDING/manual.
- [`init`](../commands/init.md): Stage then synthesize project-specific rules, five core skills plus one per major technology, and source-bound roles. Overall READY requires structural checks, `doctor` reporting `structural: READY` and a separate fresh semantic review.
- [`index`](../bin/sh-index.sh) / [`migrate`](../commands/migrate.md): Adopt an existing repo: inventory the codebase into the index layer, then enrich.
- `index <target> --preview`: Prints the bytes `index` would write and writes nothing.
- `index <target> --exclude-dir <dir>`: Leaves a generated or vendored directory (for example `ios`, `android`) out of the scan and records it in the inventory. Repeat it on every refresh. When a scan stops at a read limit, `index` prints an `INCOMPLETE:` line and you re-run with this option; when some paths could not be read, it prints an `INCOMPLETE:` line saying so.
- `index <target> --same-scope`: Refreshes with the `--exclude-dir` and `--source` options the existing inventory recorded, so nobody has to remember them. A refresh without it that drops a recorded option prints a `SCOPE:` line on stderr; a map that does not fit the format index writes is not reused and gives no `SCOPE:` line.
- [`stack`](../bin/sh_stack.py) `<target> [--check]`: Writes `ai_rules/stack.md` from the manifests and lockfiles: the only file that names package versions. `--check` compares it and changes nothing.
- [`doctor`](../bin/sh-doctor.py) `<target>`: Read-only setup report with separate structural, semantic and client fields, plus a `guards` field (CLAUDE.md imports AGENTS.md, edit guard hook registered with the right matcher, python3 available to it, open and expired runs, review lens present, memory complete). See [`commands/doctor.md`](../commands/doctor.md).
- [`finalize-init`](../bin/sh-finalize-init.py) `<target> [--apply|--recover] --evidence-dir <dir>`: Guarded refresh of a READY synthesis receipt. It rewrites only the inventory hash markers and the receipt hashes, and it stops when a semantic inventory input changes (packages, rule files, workspace files, lockfiles, workspace declarations, exclusions, scan and limitations; its own synthesis outputs and visit counters are ignored). A dry run by default; `--apply` writes through a journal kept outside the target. It refuses a Markdown context map, which is what `index` writes by default. The refresh works only when the inventory is `ai_rules/project_inventory.json`, and the policy-drift check in `generate-agents --check` does nothing for a Markdown map.
- [`tickets`](../commands/tickets.md): Accept exact ticket text or a retrieved body from an explicitly connected provider → one `specs/<feature>/` packet with its own `goal.md`. Unretrievable names stop for clarification.
- [`rules`](../commands/rules.md): **Per-directory rules**, one line each (`- **ID** sentence. (source: ...)`), in layers with one home per fact: business and decisions in the memory bank, project rules, tool rules and baseline rules (curated packs in `templates/rule-packs/`), standards the owner committed to such as the European Accessibility Act with EN 301 549 ([`standards`](../commands/standards.md)), versions only in `ai_rules/stack.md`. Resolve the nearest `RULES.md` for a path (coding/architecture/packages/testing/reviewing), or generate it from a directory's real code. Each section owned by one agent; deepest-wins cascade. Built for mixed-stack monorepos.
- [`spec`](../commands/spec.md) → [`plan`](../commands/plan.md) → [`tasks`](../commands/tasks.md): Ticket input → checkable feature spec/goal → reuse-aware plan → atomic ordered units.
- [`build`](../commands/build.md): Execute one task at a time with separate fresh tester, verifier and reviewer evidence tied to the feature goal and source revision.
- [`verify`](../commands/verify.md): A separate fresh verifier checks `specs/<feature>/goal.md`. The shell CLI returns PENDING and does not run the check.
- [`tester`](../commands/tester.md): Adversarially validate the critical `workflows/`: per journey, a clean-context agent **runs it + tries to break it** (bad inputs, kill mid-flow, races, offline, boundaries), reporting what's BROKEN, ranked P0 first. `--scan` derives candidate workflows from the app; every BROKEN feeds `learn`. The proactive complement to `verify`.
- [`document`](../commands/document.md): Docs + comments to **the project technology's own standard** (Python docstrings, TS/JS TSDoc/JSDoc, GoDoc, rustdoc, Javadoc, …) + truthful README/ARCHITECTURE. Comments the WHY, never the WHAT. Behavior-locked (re-runs the suite to prove zero logic change).
- [`ship`](../commands/ship.md): Records delivery evidence and applies explicit merger authority. Green gates do not authorize a commit, push, merge, deploy or release.
- [`pr-prepare`](../commands/pr-prepare.md): Ordered checklist before a pull request is written, pushed or updated. Grants no permission to push or merge.
- [`pr-packet`](../bin/sh-pr-packet.py) `PR_BODY.md`: Read-only structural check of a saved PR body: sections, one Before/After image, no video or local path, real test names. Claims stay UNVERIFIED.
- [`teach`](../commands/teach.md): Explain a system to a human as one self-contained interactive page: the idea, the flow, the structure, how to use it, evidence and limits. Never edits application source.
- [`learn`](../commands/learn.md): Classify feedback/corrections and add durable rules only after review (+ optional human lesson).
- [`audit`](../commands/audit.md): Health-check the bank, rules, and index. Flag stale or contradictory entries.

The source exposes the native Claude `/sdd` command and a thin Codex project-skill adapter at
`.agents/skills/sdd/SKILL.md`; native discovery and delegation must be measured in the actual client.
Every command is also a **model-invocable skill** (`skills/spec-harness*`, generated by
[`bin/sh-make-skills.sh`](../bin/sh-make-skills.sh)): an umbrella `spec-harness` orchestrator +
one skill per command (`spec-harness-build`, `spec-harness-learn`, `spec-harness-tickets`, …),
each with trigger phrases. `install` stages them in a repo's `.claude/skills/`; each routes through
the shared SDD procedure. Six reusable methods have the exact skill identifiers
`spec-harness-ponytail`, `spec-harness-grill-me`, `spec-harness-package-finder`,
`spec-harness-skill-finder`, `spec-harness-conventions` and `spec-harness-technology-profiles`.
Each has a thin Claude route under `.claude/skills/` and Codex route
under `.agents/skills/`; both point to the same installed command owner. Native discovery remains
client-dependent and unverified until measured in that client. The shell `loop.sh` is a legacy illustrative placeholder, separate from
the supported ticket entrypoint.
