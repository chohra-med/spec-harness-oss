<div align="center">

<h1><img src="docs/images/hero-pen.svg" alt="Spec Harness, my open-source AI software factory. A ticket rides one line through four parts: you decide (plan approval, push, merge), agents do the work (plan, build, report), gates check it (hooks, scripts, fresh reviewers), files remember (facts, rules, receipts). The next ticket starts with the new rule." width="100%"></h1>

**My open-source AI software factory for coding agents. Runs on your machine, locks your approved plan, and runs fresh checks before DONE. Ships with Expo, React Native and OWASP MASVS packs.**

<a href="https://casainnov.com/spec-harness?utm_source=github&utm_medium=readme&utm_campaign=done_button"><img src="docs/images/done-button.gif" alt="A robot reaches for a big DONE button and a lid falls on it: prove it first. Tester and Verifier pass, the Reviewer finds a test that was edited to pass and sends the work back. After the fix all three pass, the lid opens and DONE goes down." width="640"></a>

</div>

## How do I start?

Works with Claude Code (`/sdd`), Cursor, Antigravity and Codex (`$sdd`) in any stack. No npm needed.

**Option A: Install as a native plugin (fastest, zero repo files copied)**

```sh
# Claude Code (2.1.275+)
/plugin install spec-harness --marketplace chohra-med/spec-harness-oss

# Codex CLI
codex plugin marketplace add chohra-med/spec-harness-oss
codex plugin add spec-harness@spec-harness

# Antigravity CLI
agy plugin install https://github.com/chohra-med/spec-harness-oss
```

**Option B: Stage into a project repository (1 command, no npm)**

Needs Bash, git and Python 3.11+. On a clean branch (`git switch -c spec-harness-setup`), stage the harness (v0.8.0). It adds files, merges one edit guard hook entry into `.claude/settings.local.json`, and reports `PENDING`. It writes no project rules and never touches your app source:

```sh
curl -fsSL https://raw.githubusercontent.com/chohra-med/spec-harness-oss/main/install.sh | bash -s -- . integrate
```

Review with `git status`, commit on the branch, run `/sdd init` in Claude Code, then run `/sdd <ticket text>`.

<details>
<summary><strong>Prefer <code>npx</code> or a local clone?</strong></summary>

> [!WARNING]
> **Not on npm.** Install only from GitHub below. The `spec-harness` package on npm is unrelated.

```sh
npx -y github:chohra-med/spec-harness-oss#v0.8.0 init . integrate
```

For older Claude Code versions (before 2.1.275), register the marketplace first:

```sh
/plugin marketplace add chohra-med/spec-harness-oss
/plugin install spec-harness@spec-harness
```

</details>

**Using an agent?** Tell Claude Code, Cursor or Codex: `"read AGENTS.md in https://github.com/chohra-med/spec-harness-oss, add Spec Harness to my project at <path>, and initialise it"`.

<div align="center">

[![CI](https://github.com/chohra-med/spec-harness-oss/actions/workflows/test.yml/badge.svg)](https://github.com/chohra-med/spec-harness-oss/actions/workflows/test.yml) [![license](https://img.shields.io/github/license/chohra-med/spec-harness-oss.svg)](LICENSE) [![stars](https://img.shields.io/github/stars/chohra-med/spec-harness-oss.svg?style=social)](https://github.com/chohra-med/spec-harness-oss)

Created by [**Malik Chohra**](https://malikchohra.com/start?utm_source=github&utm_medium=readme&utm_campaign=hub) · [Code Meet AI newsletter](https://codemeetai.substack.com?utm_source=github&utm_medium=readme&utm_campaign=newsletter)

Sponsored by [AI Mobile Launcher](https://aimobilelauncher.com?utm_source=github&utm_medium=readme&utm_campaign=sponsor) and [CasaInnov](https://casainnov.com?utm_source=github&utm_medium=readme&utm_campaign=sponsor)

</div>

## Does it actually catch bugs?

In [the one-line test](./examples/one-line-test/), agents got one task in a small expense app (`Export the expenses as a CSV file`) and were graded against eight things coding agents forget:

| Who built it | Formula injection (`=`, `+`, `-`, `@`) | Two quick taps on Export |
| --- | --- | --- |
| Haiku 5.5 (5 runs) | Wrong in 5 of 5 | Wrong in 4 of 4 (5th used another package) |
| Sonnet 5.5 (5 runs) | Right in 4 of 5 | Wrong in 5 of 5 |
| **Spec Harness (1 finished run)** | **Caught before coding** | **Blocked by fresh reviewer before DONE** |

Run [the one-line test](./examples/one-line-test/) on your own agent without installing Spec Harness, or inspect your repo read-only first:

<details>
<summary><a id="test-your-repo-in-60-seconds-read-only-audit-prompt"></a><strong>Test your repo in 60 seconds (read-only audit prompt)</strong></summary>

Before installing anything, paste this prompt into Claude Code, Cursor or Codex at the root of your project. It reads `AGENTS.md`, `CLAUDE.md`, your test scripts and your CI config without writing a single file.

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

</details>

## What is enforced by code vs. by the model?

Coding agents forget project context, mark their own homework and repeat misses. Spec Harness splits enforcement cleanly between deterministic scripts and fresh agent contexts:

| Enforced by code (Bash, Python, hooks, SHA-256) | Handled by fresh agent contexts |
| --- | --- |
| PreToolUse edit guard (`sdd-gate.sh`) blocks source edits before plan approval or an open MICRO ticket | `sdd-router` sizes each ticket (MICRO, LITE, FULL) and picks the model tier |
| SHA-256 plan binding checked by `spec-harness run-state --check` | `sdd-planner` and `sdd-implementer` write the plan and build the change |
| `install-manifest.json` hashes plus digest-gated `update` and `uninstall` plans | `sdd-workflow-tester` adversarially tries to break critical journeys |
| `doctor`, `stack`, and `index` checks against manifests and lockfiles | `sdd-verifier` checks evidence and returns `RESULT: PASS` or `FAIL`; `sdd-reviewer` reads blind first; `sdd-learner` classifies misses for review |

- **You decide.** Anything bigger than a small fix waits for your plan approval, and green checks never authorize a push, merge or release.
- **Agents do the work.** A small model sizes the ticket, the strongest one plans and a fast, cheaper one builds.
- **Gates check it.** A fresh agent that did not write the code checks the goal from evidence and returns `RESULT: PASS` or `RESULT: FAIL`.
- **Files remember.** A `.memory/` bank and codebase index keep context across sessions; reviewed misses become rules the next ticket starts with.

<img src="docs/images/pillars-pen.svg" alt="Three layers, each standing on the one below. Memory bank: every session starts cold. Spec-driven development: a vague ask cannot be checked. Harness, on top: the AI marks its own homework." width="100%">

## How does a ticket move?

<div align="center">

<img src="docs/images/factory-pen.svg" alt="One ticket, add dark mode, goes through six steps in a sample app: ticket, plan, build, check, you decide, shipped. You say yes to the plan before any code. The check finds one screen that is still light and sends it back. That miss becomes a written rule, and the next plan starts with it." width="640">

</div>

- **MICRO:** one small, reversible, local fix. One ticket file, one implementer, one fresh verifier.
- **LITE:** a small multi-file change. A short packet, then a fresh tester, verifier and reviewer.
- **FULL:** anything shared, security-sensitive, multi-repo or high-risk. Full packet with separate tester, verifier and reviewer. When unsure, FULL.

<a href="https://casainnov.com/casa-factory"><img src="docs/images/software-factory-film.gif" alt="Software factory film: a request moves through spec, plan, build, review, test and verifier to human review" width="640"></a>

<sub>The software factory flow, from a request to human review (sample app, sped up). <a href="https://casainnov.com/assets/factory-film-general.html">Watch the full 60-second film</a>.</sub>

Key files: [`bin/spec-harness`](./bin/spec-harness) (CLI) · [`commands/`](./commands/) (procedures) · [`agents/`](./agents/) (roles) · [`templates/rule-packs/`](./templates/rule-packs/) (`tool-expo`, `tool-react-native`, `standard-owasp-masvs`, `standard-eu-accessibility`) · [`tests/`](./tests/) (`npm test`). Guides: [GETTING-STARTED](./docs/GETTING-STARTED.md) · [COMMANDS](./docs/COMMANDS.md) · [RUN-STATE](./docs/RUN-STATE.md) · [REFERENCE](./docs/REFERENCE.md) · [`learning_human.html`](./learning_human.html) (10-minute explainer) · [Open an issue](https://github.com/chohra-med/spec-harness-oss/issues/new).

## How does it compare?

Each line states the other project's focus and where Spec Harness adds a different layer. Check their repos for current features.

| Tool | Focus | Where Spec Harness differs |
| --- | --- | --- |
| [Spec Kit](https://github.com/github/spec-kit) | GitHub-backed PRD and spec templates | Adds a PreToolUse edit-guard hook and fresh post-build verifier and tester gates |
| [OpenSpec](https://github.com/Fission-AI/OpenSpec) | Lightweight brownfield spec workflow (`propose`, `apply`, `archive`) | Adds a model-tier router, SHA-256 plan lock and independent verification gates |
| [BMAD](https://github.com/bmad-code-org/BMAD-METHOD) | Full agile team personas for software delivery | Smaller per-ticket flow with automatic light sizing for small fixes |
| [Superpowers](https://github.com/obra/superpowers) | Broad composable skills methodology across coding agents | Synthesizes rules from your codebase and adds code-enforced edit guards |
| [Compound Engineering](https://github.com/EveryInc/compound-engineering-plugin) | Multi-host skills loop that compounds lessons | Adds deterministic PreToolUse hooks, plan hash binding and independent PASS/FAIL gates |
| [Elephant-Goldfish Model](https://github.com/google/elephant-goldfish-model) | Cold-context review of design docs before coding (stops before code review and tests) | Carries independent verification past planning into build, adversarial workflow testing and reviewed rule updates |

## Is it free?

Yes. Spec Harness is [MIT licensed](./LICENSE), free, and adds no dependency to your app.

- **Free (this repo):** the full local software factory, MIT licensed.
- **Premium mobile edition (waitlist):** for larger mobile teams; no price and nothing to buy yet ([join the list](https://aimobilelauncher.com/?utm_source=github&utm_medium=readme&utm_campaign=premium#premium)).
- **Custom team setup (CasaInnov):** [5 free 30-minute factory calls until 31 January 2027](https://casainnov.com/casa-factory?utm_source=github&utm_medium=readme&utm_campaign=custom#waitlist) for startups and agencies with 5 to 30 developers.

## Reference

<details>
<summary><strong>What the name and the model tiers mean</strong></summary>

```mermaid
flowchart LR
    A["1. Plan<br/>approved plan binds the gate briefs by hash"] --> B["2. Build<br/>router sizes the ticket and picks the model tier"]
    B --> C["3. Verify<br/>fresh tester, verifier and reviewer; green gates do not authorize a push"]
```

**Spec** means a written, checkable description of a change. **Harness** means the project memory, source-backed rules, independent checks, and learning loop around that work. Spec-driven development (SDD) is the workflow; `spec-harness` is the package and local CLI. The shared workflow entry is `/sdd` in Claude Code, or `$sdd` in Codex when the project skill is discovered.

Roles ask for a model tier: plan on the strongest model, implement on a fast cheap one, and review on whichever the token budget allows. One table in [`commands/sdd.md`](./commands/sdd.md) maps tiers to models per provider. A small model reads each ticket before classification (`sdd-router`) and picks its size, stage tiers, and files to load.

</details>

<details>
<summary><strong>The three pillars</strong></summary>

- **Memory bank**: 10-file `.memory/` bank plus a codebase index (`context_map`) to prevent cold starts and hallucinated files or symbols.
- **Spec-Driven Development**: feature-owned `spec -> goal -> plan -> tasks -> build` packet. A fresh plan goldfish reads the packet before the owner's checkpoint (FULL, and LITE with a delegated planner). The reviewer reads blind first, then with gate briefs bound by hash, and checks the optional `ai_rules/review-lens.md`. The router also names the task `type` (code, doc, research, decision or review).
- **Harness**: the ratchet (`AGENTS.md` rules that only tighten after reviewed classification), the verifier (fresh context, PASS/FAIL vs `goal.md`), the tester (clean-context agent that runs and tries to break `workflows/`), and the learning loop (feedback classified before it becomes policy).

</details>

<details>
<summary><strong>The harness, in detail: ratchet, verifier, tester, learning loop</strong></summary>

- **The ratchet**: `AGENTS.md` + `ai_rules/`. Reviewed rules only get added or sharpened; a failure does not become policy automatically.
- **The verifier**: `sdd-verifier`, a fresh context that checks `specs/<feature>/goal.md` against current evidence and returns `RESULT: PASS|FAIL`.
- **The tester**: `sdd-workflow-tester`, loads `workflows/` (ranked P0 to P2) and runs each critical journey end-to-end while trying to break it (bad inputs, killed mid-flow, races, offline, double-submits, boundary values), returning `BROKEN` plus a concrete repro.
- **The learning loop** (`learn`): `sdd-learner` captures and classifies failures, promotes repeating causes, records decisions, and turns reviewed corrections into dated rules (or recommended regression guards) and `learning/` lessons.

</details>

<details>
<summary><strong>Skills and the Codex route</strong></summary>

Claude Code uses `/sdd`. In Codex, use `$sdd` only if the project skill is discovered; otherwise open `.agents/skills/sdd/SKILL.md` and follow its shared procedure manually. Every command is also a model-invocable skill (`skills/spec-harness*`, generated by [`bin/sh-make-skills.sh`](./bin/sh-make-skills.sh)): an umbrella `spec-harness` orchestrator plus one skill per command (`spec-harness-build`, `spec-harness-learn`, `spec-harness-tickets`, and so on). `install` stages them in a repo's `.claude/skills/`. Six reusable methods have the exact skill identifiers `spec-harness-ponytail`, `spec-harness-grill-me`, `spec-harness-package-finder`, `spec-harness-skill-finder`, `spec-harness-conventions` and `spec-harness-technology-profiles`. Each has a thin Claude route under `.claude/skills/` and a Codex route under `.agents/skills/`; both point to the same installed command owner. Native discovery remains client-dependent and unverified until measured in that client.

</details>

<details>
<summary><strong>Edit guard hook</strong></summary>

`install` also stages a Claude Code `PreToolUse` hook, `.claude/spec-harness/hooks/sdd-gate.sh`, and registers it in the target's `.claude/settings.local.json` (never in the committed `settings.json`). The merge keeps every other key and hook, running it twice adds nothing, and in a git target the file is added to `.git/info/exclude` so it stays untracked. The hook is registered only when the staged file is byte-identical to the one this harness ships and executable. An existing file is kept, as every existing file is, so a changed or foreign `sdd-gate.sh` is not registered: the `hook registration:` line says why and what to do, and an earlier registration of that file is removed. For `Edit`, `Write`, `MultiEdit` and `NotebookEdit` the hook:

- guards the repo that registered it (`CLAUDE_PROJECT_DIR`, else the repo around the script), never the session's current working folder, and compares folders by identity, so a differently cased path is the same folder;
- blocks a write that lands inside another git working tree: a `.git` entry (a folder, or a file as in a linked worktree) between the root and the file, also under `.claude/`, `specs/` and the other allowed folders, or above a file outside the root; or one that reaches outside through a link. Memory, plan, scratch and temp files outside the root and outside any git tree are allowed. Side effect: when a folder above the root (for example your home folder) is itself a git repository, files outside the root below it, such as Claude Code memory files, are blocked too; keep them outside any git tree or bypass that one write by your own decision;
- blocks a source edit until some `.spec-harness/runs/*/run-state.json` lists `checkpoint` and not `summary` (run `/sdd`) or an open MICRO `specs/<feature>/ticket.md` (no `RESULT: PASS` line yet; a weaker rule than a checkpoint), and a run-state or ticket not modified for 7 days is expired and no longer opens the gate (the block message names it). It always allows `specs/`, `.spec-harness/`, `.memory/`, `.claude/`, `ai_rules/`, `learning/`, `.agents/`, `SPEC-HARNESS.md`, `AGENTS.md`, `CLAUDE.md` and every `RULES.md` (the files `/sdd init` and learn write).

A block means run `/sdd`. `SDD_BYPASS=1` in the environment lets a call through and appends a line to `.spec-harness/bypass.log` only when the call would otherwise have been blocked; it is for the person's own decision, never for getting past a block that says run `/sdd`. If the hook itself fails it allows the call and prints a warning. This gate catches mistakes and is no sandbox. `.claude/`, `.spec-harness/` and `specs/` stay writable, so an agent can change the hook, its settings or a run state, `Bash` writes are not checked, and a session started in another folder does not load this repository's hook. `spec-harness update <target> --apply <digest>` registers the hook the same way and prints a `hook registration:` line. `spec-harness doctor <target>` reports `hook_registered` (OK only when the matcher is the expected one and the script is the shipped, executable hook), `hook_python` (python3 on PATH, or the hook fails open) and `runs_current` (open and expired runs).

</details>

<details>
<summary><strong>Uninstall</strong></summary>

`spec-harness uninstall <target>` prints a plan only. It reads the install record (`.spec-harness/install.json`) and sorts each file the harness wrote under one heading:

1. Run `spec-harness uninstall <target>` and read the plan.
2. Delete only the files under `UNCHANGED since install (safe to delete)`.
3. Keep the files under `EDITED since install (review before deleting)` and `YOURS before install (never delete)`.
4. Remove the edit guard entry from `.claude/settings.local.json`; the plan prints the command (`python3 -I -B <checkout>/bin/sh-hook-register.py remove <target>`).
5. Delete `.spec-harness/`.

`ALREADY GONE` names files that no longer exist. The plan does not list generated synthesis outputs (rules, skills, role bindings and the receipt), so those stay until you remove them yourself. A target installed before 0.4.0 has no record, so `uninstall` exits 1 and says so; check `git status` yourself.

</details>

<details>
<summary><strong>Platform support</strong></summary>

| Platform | Status |
| --- | --- |
| macOS | Supported. CI runs the suite on the latest macOS runner. |
| Linux | Supported. CI runs the suite on the latest Ubuntu runner. |
| Windows, native | Not supported. |
| Windows, WSL2 | Works like Linux. `doctor` reports it that way. |

Prerequisites: Bash, git, Python 3.11 or later, npm (only for `npx`), tar, and a sha256 tool (`shasum` or `sha256sum`). The suite does not need `rg`.

</details>

## More from Code Meet AI

**Open source:** [wireai-rn](https://github.com/chohra-med/wireai-rn) · [expo_boilerplate](https://github.com/chohra-med/expo_boilerplate) · [colorway-c-brand](https://github.com/chohra-med/colorway-c-brand) · [claude_design_skill](https://github.com/chohra-med/claude_design_skill)
**Products:** [Second Brain Starter](https://github.com/chohra-med/second-brain-starter) ([site](https://casainnov.com/second-brain)) · [Builder AI OS](https://choumed.gumroad.com/l/builder-ai-os?utm_source=github&utm_medium=readme&utm_campaign=more) · [AI Mobile Launcher](https://aimobilelauncher.com) · [AI Web Launcher](https://aiweblauncher.com) · [Wire AI](https://getwireai.com) · [CasaInnov](https://casainnov.com)
**Follow:** [Newsletter](https://codemeetai.substack.com) · [YouTube](https://youtube.com/@codemeetai)
