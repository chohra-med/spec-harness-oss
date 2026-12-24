# Command: `learn`, capture feedback and review proposed learning

> `learn` preserves the raw correction, proposes one testable cause and owner, then uses the
> project's existing human or reviewer authority before changing canonical policy.

## When to run it

- A human correction, code-review finding, postmortem or verifier/tester failure.
- At the end of a build when a reusable rule may have been learned.
- A decision made during a ticket that later tickets should follow.

The `sdd-learner` role runs this procedure in a fresh context. It improves rules and project
skills; it never edits application source.

## Invocation

```text
spec-harness learn "<feedback or correction>"
spec-harness learn --from .memory/80-feedback.md
```

## Procedure

1. **Capture.** Append the original feedback to `.memory/80-feedback.md` with date, triggering
   file or behavior, expected behavior and exact evidence. Preserve the raw signal. Record a decision, its options and
   its reason in `.memory/60-decisions.md`.
2. **Propose.** Distill one testable cause and candidate rule. Label it proposed; do not modify
   canonical rules during capture or classification. A cause or decision that appears in two or more
   entries is a candidate even when each entry was a one-off.
3. **Classify.** Name the candidate owner, package path and concern (`Coding`, `Architecture`,
   `Packages`, `Testing`, `Reviewing`, or another applicable concern). Check that the evidence
   supports the cause and that the owner is current. A one-off, unsupported cause, rule conflict or
   unresolved owner stays captured/proposed and returns PENDING.
4. **Review.** Obtain the decision from the project's existing human or reviewer authority. Record
   the decision and evidence alongside the proposal. If rejected or deferred, keep the raw feedback
   and proposed classification; stop without changing canonical policy.
5. **Apply only after approval.** Append or sharpen the dated rule, or correct the project skill, in
   its reviewed canonical owner.
   Preserve history and unrelated policy. If another current rule conflicts, stop and return it to
   its owner rather than silently replacing it.
6. **Report stale bindings.** Name the roles and skills whose cited source, rule owner, package
   path or concern changed. The learner does not regenerate them: the orchestrator runs the guarded
   refresh in `.claude/commands/sdd.md` and the structural check. Until that passes, readiness is
   PENDING.

## Resolving a lesson that conflicts with an adopted rule

The learner never overrides an adopted rule. When a proposed lesson conflicts with one, record it as
proposed in `.memory/80-feedback.md` with both rule citations, report PENDING and ask the project's
review authority to decide. If the decision is for the lesson, add a dated `EXPLICIT` carve-out to the
adopted rule file, directly after the conflicting rule. Scope the carve-out as narrowly as the decision
(name the case, package or path it covers, and nothing wider), and record the decision in
`.memory/60-decisions.md`. Only then report `LEARNED`, with the carve-out as the applied file. If the
decision keeps the rule, leave the rule unchanged and record the lesson as rejected with the decision.

## Capture at the correction, and the lesson list

The procedure above runs when someone starts it. These three habits make the capture happen at the
moment of a correction and make later tickets read what was learned. They add no status and no
authority: review and approval stay as steps 4 and 5 say.

1. **Capture at the correction.** When the person corrects the work in the middle of a ticket,
   append one dated entry to `.memory/80-feedback.md` at once, marked `Status: pending`, with the
   person's words verbatim, what the session did and the likely owner file. Then continue the
   ticket. Change no rule at that moment. At the end of the ticket, list every entry still marked
   pending and run `learn` on each (steps 2 to 5).
2. **The lesson list.** When a rule is applied (step 5), add one row to `learning/lessons/LESSONS.md`:
   an ID, when it applies, the rule in a few words, its canonical owner, its status and the date.
   Read the list at the start of every ticket and open the owner of each row whose "When" matches.
   The row is a pointer; the owner holds the rule. Keep the list under 40 rows; over that, propose
   merges to the review authority and never drop a row silently.
3. **The use log.** After following a lesson, append one line to `learning/lessons/uses.md`:
   `<date and time> | <lesson ID> | <role or tool> | followed / blocked-a-miss / not-followed | <evidence>`.
   A line is evidence for a later review. On its own it never changes a lesson's status.

`learn` is read when it runs, so on their own these habits reach no ticket. A project that wants them
adds two lines to its own `AGENTS.md`; the installer does not add them:

```markdown
- At the start of every ticket, read `learning/lessons/LESSONS.md` when it exists and open the owner of each row whose "When" matches.
- When the person corrects the work, append one entry marked `Status: pending` to `.memory/80-feedback.md`, then continue. At the end of the ticket, run `learn` on every pending entry.
```

`LESSONS.md` and `uses.md` are for the agents. The optional human lesson notes in the same folder
(see "Human learning" below) are a different thing and keep their own files.

Shape of the list, with invented example rows:

```markdown
| ID | When | Rule | Owner | Status | Since |
|---|---|---|---|---|---|
| L01 | EXAMPLE: adding a dependency | Check the allowed list before installing | `ai_rules/rules/frequent_rules.md`, Packages | applied | 2030-01-10 |
| L02 | EXAMPLE: writing a test for a date | Fix the clock in the test; never read the real time | nearest `RULES.md`, Testing | applied | 2030-01-12 |
```

`hooks/correction-reminder.py` is an optional Claude Code prompt hook for habit 1. When a message
reads as a correction it prints one line that asks for the pending entry. It writes nothing and exits
0 on any error. The installer does not install or register it; a project that wants it copies the
file and adds it as a `UserPromptSubmit` command hook. Other tools have no such hook: there the
session decides when a message is a correction.

## Human learning (optional)

After review, a reusable technique may be recorded in `learning/NOTES.md` or
`learning/lessons/`. A one-off does not need a lesson.

## Output

Before an approved rule is applied, report:

```text
PENDING: feedback captured; classification proposed
  captured: .memory/80-feedback.md
  proposed: <cause and candidate rule>
  owner: <candidate file, package and concern>
  review: <existing authority and pending/approved/rejected decision>
```

After the existing authority approves and the rule is applied, report:

```text
LEARNED: <one-line testable rule>
  captured: .memory/80-feedback.md
  reviewed: <decision evidence>
  applied: <canonical file> (package + concern)
  stale bindings: <affected paths for the orchestrator to refresh, or none>
  readiness: <exact check and result, or PENDING reason>
  taught: <lesson path, or skipped with reason>
```

`LEARNED` means reviewed and applied. Capturing feedback or proposing a classification alone is
never `LEARNED`; feedback capture does not authorize policy mutation or external effects.
