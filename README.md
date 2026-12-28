<div align="center">

<h1><img src="docs/images/hero-pen.svg" alt="Spec Harness, my open-source AI software factory. A ticket rides one line through four parts: you decide (plan approval, push, merge), agents do the work (plan, build, report), gates check it (hooks, scripts, fresh reviewers), files remember (facts, rules, receipts). The next ticket starts with the new rule." width="100%"></h1>

**My open-source AI software factory for iOS and Android apps. It runs on your machine, locks the plan you approved, and a separate verifier answers PASS or FAIL.**

<a href="https://casainnov.com/spec-harness?utm_source=github&utm_medium=readme&utm_campaign=done_button"><img src="docs/images/done-button.gif" alt="A robot reaches for a big DONE button and a lid falls on it: prove it first. Tester and Verifier pass, the Reviewer finds a test that was edited to pass and sends the work back. After the fix all three pass, the lid opens and DONE goes down." width="640"></a>

</div>

**Want proof before you install?** Try [the one-line test](./examples/one-line-test/) (one task in a small app, eight things coding agents forget) or paste the [60-second read-only repo audit](#test-your-repo-in-60-seconds-read-only-audit-prompt) into your agent below.

## How do I start?

It works with Claude Code (`/sdd`), Cursor and Codex (`$sdd`, when the project skill is discovered), in any stack, and it ships rule packs for Expo, React Native and OWASP MASVS. You need Bash, git and Python 3.11+. Node is needed only for `npx`. Run these from the root of your app project.

1. Start on a clean branch:

   ```sh
   git switch -c spec-harness-setup
   ```

2. Stage the harness (v0.8.0). It adds files, merges one edit guard hook entry into `.claude/settings.local.json`, and reports `PENDING`. It writes no project rules and never touches your app source. Not on npm: this runs straight from GitHub.

   ```sh
   npx -y github:chohra-med/spec-harness-oss#v0.8.0 init . integrate
   ```

3. Review it with `git status`, then commit it on the branch.

4. In Claude Code, run `/sdd init`. It reads your codebase and writes the project's rules, skills and roles.

5. Run one small ticket with `/sdd <ticket text>`.

<div align="center">

[![license](https://img.shields.io/github/license/chohra-med/spec-harness-oss.svg)](LICENSE) [![stars](https://img.shields.io/github/stars/chohra-med/spec-harness-oss.svg?style=social)](https://github.com/chohra-med/spec-harness-oss)

Created by [**Malik Chohra**](https://malikchohra.com/start?utm_source=github&utm_medium=readme&utm_campaign=hub) · [Code Meet AI newsletter](https://codemeetai.substack.com?utm_source=github&utm_medium=readme&utm_campaign=newsletter)

Sponsored by [AI Mobile Launcher](https://aimobilelauncher.com?utm_source=github&utm_medium=readme&utm_campaign=sponsor) and [CasaInnov](https://casainnov.com?utm_source=github&utm_medium=readme&utm_campaign=sponsor)

</div>

## Test your repo in 60 seconds (read-only audit prompt)

Before installing anything, see where a coding agent in your current repository can claim "done" with no independent check. Paste this prompt into Claude Code, Cursor or Codex at the root of your project. It reads `AGENTS.md`, `CLAUDE.md`, your test scripts and your CI config without writing a single file.

```text
Audit this repository's verification gaps for AI coding agents. Read files only: do not create, edit, move or delete any file, and do not run commands that modify state.

Inspect:
1. Agent instruction files (AGENTS.md, CLAUDE.md, .cursor/rules/, CONTRIBUTING.md): look for rules that tell an agent how to prove a change works before claiming "done", and note any gap where the builder grades its own output.
2. Test scripts and package commands (package.json, Makefile, pyproject.toml, tests/): check what runs locally, whether tests can skip silently, and whether UI, integration or edge-case paths lack automated checks.
3. CI workflows (.github/workflows/ or equivalent): check what runs on pull requests, what is missing from local checks, and where an agent can pass local lint or unit tests while breaking a real user flow.
4. Git and review guardrails: check whether anything blocks edits before a plan is approved or catches unrequested scope drift.

Print:
- The top 3 places in this repository where an AI agent can plausibly say "done" while shipping a bug or incomplete change (cite the exact file paths).
- One concrete, copy-paste verifier check tailored to this repository that a separate fresh agent could run after any ticket to return PASS or FAIL from evidence alone.

Change nothing. Report only.
```

Want to see what your own agent misses on a real task? Run [the one-line test](./examples/one-line-test/) on a small expense app without installing Spec Harness.

## What does it do for me?

Your coding agent says "done" and it isn't. It forgets your project every session, marks its own homework, and repeats the same mistakes. The four parts in the picture are the fix.

- **You decide.** Anything bigger than a small fix waits for you to approve its plan before code is written. Your approval stores the plan's SHA-256, so a plan that changes later fails the [run check](./docs/RUN-STATE.md). Green checks are not permission: a push, a merge or a release needs your own yes.
- **Agents do the work.** A small model sizes the ticket, the strongest one plans and a fast, cheaper one builds.
- **Gates check it.** A fresh agent that did not build the change checks the ticket's goal against evidence and returns `RESULT: PASS` or `RESULT: FAIL`. A tester, a reviewer and an edit guard hook sit around it.
- **Files remember.** A `.memory/` bank and a codebase index, so the agent starts each ticket knowing the app. `/sdd init` derives rules and roles from your source and cites the lines it used. Review them before you trust them. A confirmed miss becomes a reviewed rule that the next ticket starts with.

Underneath are three layers, and each one removes a problem.

<img src="docs/images/pillars-pen.svg" alt="Three layers, each standing on the one below. Memory bank: every session starts cold. Spec-driven development: a vague ask cannot be checked. Harness, on top: the AI marks its own homework." width="100%">

## How does a ticket move?

<div align="center">

<img src="docs/images/factory-pen.svg" alt="One ticket, add dark mode, goes through six steps in a sample app: ticket, plan, build, check, you decide, shipped. You say yes to the plan before any code. The check finds one screen that is still light and sends it back. That miss becomes a written rule, and the next plan starts with it." width="640">

</div>

A small model reads each ticket and sizes it, so the strong model only works on what needs it:

- **MICRO:** one small, reversible, local fix. One ticket file, one implementer, one fresh verifier.
- **LITE:** a small multi-file change. A short packet, then a fresh tester, verifier and reviewer.
- **FULL:** anything shared, security-sensitive, multi-repo or high-risk. Full packet with separate tester, verifier and reviewer. When unsure, FULL.

<a href="https://casainnov.com/casa-factory"><img src="docs/images/software-factory-film.gif" alt="Software factory film: a request moves through spec, plan, build, review, test and verifier to human review" width="640"></a>

<sub>The software factory flow, from a request to human review (sample app, sped up). <a href="https://casainnov.com/assets/factory-film-general.html">Watch the full 60-second film</a>.</sub>

## What do I get, and is it free?

The commands are real files you can open:

- [`bin/spec-harness`](./bin/spec-harness): the Bash CLI (`init`, `index`, `doctor`, `status`, `update`, `uninstall` and more).
- [`commands/`](./commands/): one procedure per command, from `/sdd` to `verify`, `tester`, `learn` and `audit`.
- [`agents/`](./agents/): the roles (router, planner, implementer, tester, verifier, reviewer, merger, learner).
- [`templates/rule-packs/`](./templates/rule-packs/): curated packs, including `tool-expo`, `tool-react-native`, `standard-owasp-masvs` and `standard-eu-accessibility`.
- [`tests/`](./tests/): the suite behind `npm test`.

Every command with its exact options: [docs/COMMANDS.md](./docs/COMMANDS.md). Install from a checkout, updating and what leaves your machine: [docs/REFERENCE.md](./docs/REFERENCE.md).

**Is it free?** Yes. Spec Harness is open source under the [MIT license](./LICENSE). It adds no dependency to your app and edits no application source during install. There are two more doors, both for teams.

| | Free | Premium mobile edition | Custom |
| --- | --- | --- | --- |
| **For** | Anyone who builds with a coding agent | Bigger mobile teams | Startups and agencies with 5 to 30 developers |
| **Today** | The whole factory in this repo | A list. No price and nothing to buy. It opens when enough teams join | A factory set up around your app by CasaInnov, by inquiry |
| **Next step** | [Start here](#how-do-i-start) | [Join the list](https://aimobilelauncher.com/?utm_source=github&utm_medium=readme&utm_campaign=premium#premium) | [5 free 30-minute calls until 31 January 2027](https://casainnov.com/casa-factory?utm_source=github&utm_medium=readme&utm_campaign=custom#waitlist) |

## What next?

- **New here?** [`learning_human.html`](./learning_human.html) is a ten-minute interactive explainer. The installer copies it into your project and `/sdd init` opens it for you.
- **Not sure you need this?** Give the agent you already use [the one-line test](./examples/one-line-test/): one line of work in a small app, then a list of eight things it can forget. It runs without Spec Harness.
- **Using an agent?** Point it here and say "read AGENTS.md in this repository and add Spec Harness to my project at `<path>`". [`AGENTS.md`](./AGENTS.md) covers install, workflow and where things live.
- **Existing project with its own `CLAUDE.md`?** Follow [docs/GETTING-STARTED.md](./docs/GETTING-STARTED.md): ten steps from a clean branch to a first verified ticket, and how to undo it.
- Ticket state you can resume: `spec-harness run-state --check <ticket>` ([docs/RUN-STATE.md](./docs/RUN-STATE.md)).
- **Did it go wrong, or is something missing?** [Open an issue](https://github.com/chohra-med/spec-harness-oss/issues/new) and tell me what your agent did. One line is enough.

## Uninstall

`spec-harness uninstall <target>` prints a plan only. It reads the install record
(`.spec-harness/install.json`) and sorts each file the harness wrote under one heading. To remove the install:

1. Run `spec-harness uninstall <target>` and read the plan.
2. Delete only the files under `UNCHANGED since install (safe to delete)`.
3. Keep the files under `EDITED since install (review before deleting)` and `YOURS before install (never delete)`.
4. Remove the edit guard entry from `.claude/settings.local.json`; the plan prints the command
   (`python3 -I -B <checkout>/bin/sh-hook-register.py remove <target>`). It removes only the harness entry and
   keeps every other key and hook.
5. Delete the harness state directory, `.spec-harness/`.

`ALREADY GONE` names files that no longer exist, so there is nothing to delete. The plan does not list the
generated synthesis outputs (rules, skills, role bindings and the receipt), so those stay until you remove them
yourself. A target installed before 0.4.0 has no record, so `uninstall` exits 1 and says so, and you must check
`git status` yourself.

## Reference

<details>
<summary><strong>What the name and the model tiers mean</strong></summary>

<br>

```mermaid
flowchart LR
    A["1. Plan<br/>approved plan binds the gate briefs by hash"] --> B["2. Build<br/>router sizes the ticket and picks the model tier"]
    B --> C["3. Verify<br/>fresh tester, verifier and reviewer; green gates do not authorize a push"]
```

<br>

**Spec** means a written, checkable description of a change. **Harness** means the project memory, source-backed rules, independent checks, and learning loop around that work. Spec-driven development (SDD) is the workflow; `spec-harness` is the package and local CLI. The shared workflow entry is `/sdd` in Claude Code, or `$sdd` in Codex when the project skill is discovered.

The method stages the harness, inspects the target repository, derives project-bound rules and roles from its source, then takes one ticket through independent checks. The harness keeps project context and reviewed corrections available for later work.

Roles ask for a model tier: plan on the strongest model, implement on a fast cheap one,
and review on whichever the token budget allows. One table in [`commands/sdd.md`](./commands/sdd.md)
maps tiers to models per provider, so changing provider means filling one column.
A small model reads each ticket before it is classified (`sdd-router`) and decides its size, the tier for each stage
and the files to load, so the strong model only works on what needs it.

Small fixes take a light route: one ticket file, one implementer and one fresh verifier. Larger or
riskier work keeps the full packet with separate tester, verifier and reviewer.

</details>

<details>
<summary><strong>The three pillars</strong></summary>

<br>

<br>

Everything in Spec Harness is one of three things. The name is literal: **Spec** + **Harness**.

- **Memory bank**: The context/memory engine: a 10-file `.memory/` bank + an index of the codebase (`context_map`). Persistent project context and a codebase index. Addresses: Cold start every session; hallucinated files/symbols.
- **Spec-Driven Development**: A feature-owned `spec → goal → plan → tasks → build` packet. The project-bound planner and implementer work with fresh tester, verifier and reviewer contexts; researcher and merger roles are selected when needed. A fresh plan goldfish reads the packet before the owner's checkpoint (FULL, and LITE with a delegated planner). The reviewer reads blind first, then with the gate briefs that the approved plan binds by hash, and checks the optional project lens `ai_rules/review-lens.md`; the router also names the task `type` (code, doc, research, decision or review). Addresses: A structured path from ticket to checkable tasks with project-bound roles.
- **Harness**: The ratchet (`AGENTS.md` rules that only tighten after reviewed classification) + the **verifier** (a fresh context, PASS/FAIL vs the feature's checkable goal) + the **tester** (a separate agent that adversarially runs + breaks the critical `workflows/`) + the **learning loop** (feedback is classified before it becomes policy). Addresses: Reviewed feedback, independent verification, and checks for critical project workflows.

</details>

<details>
<summary><strong>The harness, in detail: ratchet, verifier, tester, learning loop</strong></summary>

<br>

<br>

The harness has four moving parts that together make the system *converge* instead of drift:

- **The ratchet**: `AGENTS.md` + `ai_rules/`. Reviewed rules only get added or sharpened; a failure does not become policy automatically.
- **The verifier**: `sdd-verifier`, a fresh context that checks
  `specs/<feature>/goal.md` against current evidence and returns `RESULT: PASS|FAIL`. It works from
  the ticket goal and evidence.
- **The tester**: `sdd-workflow-tester`, the proactive complement to the verifier. It loads the
  `workflows/` bank (critical journeys, ranked P0→P2) and, per journey, a clean-context agent *runs
  it end-to-end and adversarially tries to break it* (bad inputs, killed mid-flow, races, offline,
  double-submits, boundary values), returning `BROKEN` + a concrete repro. The verifier checks *a
  change* against the goal; the tester checks *reality* against the critical journeys.
- **The learning loop** (`learn`): the verifier or tester records a failure; `learn` captures and
  classifies it, then a reviewed durable correction can become a dated rule (a BROKEN workflow can
  also yield a recommended regression guard). The `sdd-learner` agent owns it: it also records
  decisions, promotes a cause that repeats, and corrects project skills as well as rules. Feedback never evaporates. The machine learns from its failures
  (→ rules); the operator learns from its wins (→ `learning/` lessons). *This is the "loop",
  reframed: not a cron schedule, a learning schedule.*

</details>

<details>
<summary><strong>How it compares</strong></summary>

<br>

Other tools work on the same problem. These lines use each project's own words. Check their pages for the current state.

- [Spec Kit](https://github.com/github/spec-kit): "Build with a spec, fix a bug, or assess an idea". Backed by GitHub and widely used. Spec Harness adds a separate verifier and an edit guard hook.
- [OpenSpec](https://github.com/Fission-AI/OpenSpec): "The most loved spec framework." A light "agree before you build" flow with a large following. Spec Harness adds a model router and independent gates.
- [BMAD](https://github.com/bmad-code-org/BMAD-METHOD): "Agile AI Driven Development". A full set of agile roles for a whole team. Spec Harness is smaller and runs per ticket, with a light route for small fixes.
- [Superpowers](https://github.com/obra/superpowers): "An agentic skills framework & software development methodology that works." A broad skills library with a big community. Spec Harness writes rules from your own codebase.
- [Compound Engineering](https://github.com/EveryInc/compound-engineering-plugin): "AI skills that make each unit of engineering work easier than the last." Built around lessons that carry forward. Spec Harness also turns reviewed corrections into rules, and adds gates.

</details>

<details>
<summary><strong>Skills and the Codex route</strong></summary>

<br>

Claude Code uses `/sdd`. In Codex, use `$sdd` only if the project skill is discovered; otherwise open `.agents/skills/sdd/SKILL.md` and follow its shared procedure manually. Every command is also a model-invocable skill (`skills/spec-harness*`, generated by [`bin/sh-make-skills.sh`](./bin/sh-make-skills.sh)): an umbrella `spec-harness` orchestrator plus one skill per command (`spec-harness-build`, `spec-harness-learn`, `spec-harness-tickets`, and so on). `install` stages them in a repo's `.claude/skills/`. Six reusable methods have the exact skill identifiers `spec-harness-ponytail`, `spec-harness-grill-me`, `spec-harness-package-finder`, `spec-harness-skill-finder`, `spec-harness-conventions` and `spec-harness-technology-profiles`. Each has a thin Claude route under `.claude/skills/` and a Codex route under `.agents/skills/`; both point to the same installed command owner. Native discovery remains client-dependent and unverified until measured in that client.

</details>

<details>
<summary><strong>Edit guard hook</strong></summary>

<br>

`install` also stages a Claude Code `PreToolUse` hook, `.claude/spec-harness/hooks/sdd-gate.sh`, and
registers it in the target's `.claude/settings.local.json` (never in the committed `settings.json`). The
merge keeps every other key and hook, running it twice adds nothing, and in a git target the file is added
to `.git/info/exclude` so it stays untracked. The hook is registered only when the staged file is
byte-identical to the one this harness ships and executable. An existing file is kept, as every existing file
is, so a changed or foreign `sdd-gate.sh` is not registered: the `hook registration:` line says why and what to
do, and an earlier registration of that file is removed. For `Edit`, `Write`, `MultiEdit` and `NotebookEdit` the hook:

- guards the repo that registered it (`CLAUDE_PROJECT_DIR`, else the repo around the script),
  never the session's current working folder, and compares folders by identity, so a differently cased path is the same folder;
- blocks a write that lands inside another git working tree: a `.git` entry (a folder, or a file as in a linked
  worktree) between the root and the file, also under `.claude/`, `specs/` and the other allowed folders, or above a
  file outside the root; or one that reaches outside through a link. Memory, plan, scratch and temp files outside
  the root and outside any git tree are allowed. Side effect: when a folder above the root (for example your
  home folder) is itself a git repository, files outside the root below it, such as Claude Code memory files, are
  blocked too; keep them outside any git tree or bypass that one write by your own decision;
- blocks a source edit until some `.spec-harness/runs/*/run-state.json` lists `checkpoint` and not
  `summary` (run `/sdd`) or an open MICRO `specs/<feature>/ticket.md` (no `RESULT: PASS` line yet; a weaker rule
  than a checkpoint), and a run-state or ticket not modified for 7 days is expired and no longer opens the
  gate (the block message names it). It always allows `specs/`, `.spec-harness/`, `.memory/`, `.claude/`, `ai_rules/`, `learning/`, `.agents/`, `SPEC-HARNESS.md`, `AGENTS.md`, `CLAUDE.md` and every `RULES.md` (the files `/sdd init` and learn write).

A block means run `/sdd`. `SDD_BYPASS=1` in the environment lets a call through and appends a line to
`.spec-harness/bypass.log` only when the call would otherwise have been blocked; it is for the person's own
decision, never for getting past a block that says run `/sdd`. If the hook itself fails it allows the call and
prints a warning. This gate catches mistakes and is no sandbox. `.claude/`, `.spec-harness/` and `specs/` stay
writable, so an agent can change the hook, its settings or a run state, `Bash` writes are not checked, and a
session started in another folder does not load this repository's hook. `spec-harness update <target> --apply <digest>` registers the hook the same way and prints a `hook registration:` line. `spec-harness doctor <target>` reports `hook_registered` (OK only when the matcher is the expected one and the script is the shipped, executable hook), `hook_python` (python3 on PATH, or the hook fails open) and `runs_current` (open and expired runs).

</details>

<details>
<summary><strong>Platform support</strong></summary>

<br>

| Platform | Status |
| --- | --- |
| macOS | Supported. CI runs the suite on the latest macOS runner. |
| Linux | Supported. CI runs the suite on the latest Ubuntu runner. |
| Windows, native | Not supported. |
| Windows, WSL2 | Works like Linux. `doctor` reports it that way. |

Prerequisites: Bash, git, Python 3.11 or later, npm (only for `npx`), tar, and a sha256 tool (`shasum` or
`sha256sum`). The suite does not need `rg`.

</details>

## More from Code Meet AI

**Open source:** [wireai-rn](https://github.com/chohra-med/wireai-rn) · [expo_boilerplate](https://github.com/chohra-med/expo_boilerplate) · [colorway-c-brand](https://github.com/chohra-med/colorway-c-brand) · [claude_design_skill](https://github.com/chohra-med/claude_design_skill)
**Products:** [Second Brain Starter](https://github.com/chohra-med/second-brain-starter) ([site](https://casainnov.com/second-brain)) · [Builder AI OS](https://choumed.gumroad.com/l/builder-ai-os?utm_source=github&utm_medium=readme&utm_campaign=more) · [AI Mobile Launcher](https://aimobilelauncher.com) · [AI Web Launcher](https://aiweblauncher.com) · [Wire AI](https://getwireai.com) · [CasaInnov](https://casainnov.com)
**Follow:** [Newsletter](https://codemeetai.substack.com) · [YouTube](https://youtube.com/@codemeetai)
