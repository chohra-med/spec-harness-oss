# Reference

Moved from the README, unchanged. The install, update, hook, uninstall and platform steps that tests and other docs point at stay in the README.

## What this is (and isn't)

- **It is** a portable, stack-agnostic system for project memory, bounded package inventory,
  source-backed rules and skills, SDD roles, independent gates, and a learning loop. It adds no
  application dependency. The source commands use Bash. Python 3.11+ is required for the complete
  index-and-check flow. This source repository is MIT-licensed; see [LICENSE](../LICENSE). Run the
  CLI with `npx` from GitHub, from a checkout, or from a locally packed tarball. This source release
  is not published to npm; the registry package with the same name is unrelated. Model-led work needs a capable client; the shell stages files and reports
  `PENDING` rather than claiming that agents ran.
- **It runs the dev, not the product.** The harness guides the development workflow; the shipped
  application remains yours.

## Install and stage from a checkout

Clone the source and run the CLI directly; npm is not needed for this route:

```sh
git clone https://github.com/chohra-med/spec-harness-oss.git
cd spec-harness-oss
TARGET="/path/to/existing-project"
PATH="$PWD/bin:$PATH" spec-harness install "$TARGET" integrate
```

The install also copies `.claude/spec-harness/dispatch-check.py` and its `sh_safe_io.py` sibling. Before a LITE or FULL gate, the orchestrator runs `python3 -I -B .claude/spec-harness/dispatch-check.py --dispatch <absolute-payload>`. A valid result checks dispatch and identity only; it does not run or approve a gate. Existing custom files are preserved and reported as conflicts.

`install-manifest.json` lists every file `install` stages and where each one comes from. `bash tests/install-manifest-contract.sh` (run it from a clone of this repository; the packed archive does not include `tests/`) runs a real install into an empty git repository and checks the result against that list, byte for byte.

To install the CLI from a local tarball instead, run `npm pack` from the checkout, then install the
filename it prints. For the current version, that is:

```sh
npm install --global ./spec-harness-0.7.0.tgz
```

Staging reports `PENDING`. It copies a scaffold; it does not synthesize project rules, run agents,
or execute independent gates. With a capable client, inspect the target repository first, then run
`/sdd init` to derive project-bound rules and roles from its source. Use `/sdd <exact ticket body>`
for one ticket and collect independent tester, verifier, and reviewer results against that ticket's
goal and source revision.

Claude Code uses `/sdd`. In Codex, use `$sdd` only if the project skill is discovered; otherwise
open `.agents/skills/sdd/SKILL.md` and follow its shared procedure manually. Skill-file presence
alone does not prove native discovery or delegation. Native skill discovery, live Context7/Vercel
matching, and the result of a first real-ticket run remain unverified for this release.

## Guardrails: current procedures and MCP examples

The current package includes the SDD verifier and delivery-authority procedures described above.
Three optional release-guardrail examples (`release-preflight`, `eas-env-sync`, and
`backend-secrets-lock`) are historical references: their skill directories and check scripts are
absent from the current source and package, so they are not executable from this distribution.

The current procedure and authority map for verification, learning review, and delivery is in
[**docs/GUARDRAILS.md**](./GUARDRAILS.md). The July 2026 illustrative MCP map is in
[**docs/MCP-SERVERS.md**](./MCP-SERVERS.md); verify vendor details against current official
documentation before connecting a tool.

## Updating

An agent that is asked to check or update an install reads the skill `skills/spec-harness-guide/SKILL.md` (installed as `.claude/skills/spec-harness-guide/SKILL.md`). It covers the commands below and how to confirm that each fix landed.

Pull the new version of the source, then update the installed target. Nothing is applied until you
run it with the digest the plan printed:

```sh
git -C <checkout> pull --ff-only
spec-harness status <target>                    # installed version and commit, and the source version
spec-harness update <target>                    # plan only: one state per file, and a digest
spec-harness update <target> --apply DIGEST     # apply exactly that plan
```

Each planned file is one of these states:

- `UNCHANGED`: the installed bytes already match the new source.
- `UPDATE`: you have not edited the file, so it is replaced.
- `CUSTOMIZED-KEEP`: you edited the file and the source did not change, so your edit is kept.
- `MERGE`: you edited the file and the source changed without overlap; a clean three-way merge is written.
- `CONFLICT`: the merge overlaps. `<file>.spec-harness-proposed` is written next to the file, and the
  file itself is left for you to resolve.
- `NEW`: a file the new version adds.
- `REMOVED-UPSTREAM`: a file the new version no longer ships. It is listed, and never deleted.

Generated synthesis outputs are not touched. If the project has a synthesis receipt and the update writes an
`UPDATE`, `NEW` or `MERGE` file, the update marks synthesis stale, and `spec-harness generate-agents --check`
reports it until you run `/sdd init` again. An update that writes only `CONFLICT` proposals does not mark it.

## Security

As shipped, the scripts in `bin/` make no network request. Installing, indexing, checking and finalizing read and
write local files only. Each `npx -y github:` command fetches this package from GitHub before it runs. The `git clone`
route fetches the repository. (`npx` is the Node package runner.)
`bin/loop.sh` is a template. It calls a placeholder, `your-agent-cli`, and is written to call a model's command-line
tool such as `claude -p`. Once you wire one in, that loop sends requests over the network.

`/sdd init` and `/sdd <ticket>` are model-led steps. Here the client is the coding agent you run them in (Claude Code,
or Codex through its project-skill adapter). In them, the client sends the files it reads to the model provider it uses.
For `/sdd init` that means: your project instruction files (such as `AGENTS.md`, `RULES.md`, `CONTRIBUTING.md`,
`ai_rules/`, `.memory/`, `.cursor/rules/`, `.agents/`) and your `README.md`; the project structure; package manifests
and lockfiles; relevant tests and configuration; the source sample that `index` records; the first-party source the
procedure opens; and project-local installed skills. Read your client's data terms before you run these steps on private code.

The inventory sample is capped as follows. A package with no `--source` path gets up to five files by default. A `--source` path applies to the package it names; other packages still get the default. The `--source` list is capped at five paths in total. Every sampled file is capped at 128 KiB, the whole sample at 2 MiB, and each instruction file at 256 KiB. A source or instruction file over its cap is left out and recorded as excluded, except a generated output the receipt registers, where `index` stops with a PENDING message and exit 1; a `--source` file over 128 KiB also stops `index` with exit 1. A manifest over 256 KiB is recorded as unreadable and listed under excluded paths. A manifest in any format other than `package.json`, `pyproject.toml` and `composer.json` (such as `go.mod`, `Cargo.toml` or `pom.xml`) is marked unsupported at any size, because `index` does not parse that format, so the project cannot pass this check as a real fix until a later release of index reads that format, then re-run index. This is a known limit. After initialisation, `generate-agents --check` fails with a message containing "unsupported or unreadable manifest" until the manifest clears it. The check clears in four ways once index has run again: the manifest is made smaller (for size only), it is moved outside the project folder, it is moved into a directory that is skipped by name (such as `node_modules`, `build`, `dist`, `vendor`, `target` or `coverage`), or it is repaired so that it parses. The skipped-directory move clears the check without the file being read, so it is not a fix. A malformed package.json, pyproject.toml or composer.json is marked unsupported, or unreadable when it is over 256 KiB. `--check` does not run `index`, so after any change run `index` again, then refresh the synthesis outputs (the generated rule, skill and role files the receipt lists). For the default Markdown context map, which `finalize-init` refuses to refresh, re-run init for a Markdown context map. The init procedure may open more first-party source than the sample (`commands/init.md:18`). The code cannot enforce a bound on that reading, so check the source each rule cites in step 9.

Three method or role files can reach the network. `skill-finder` (`commands/skill-finder.md`, step 3, line 7) runs `DISABLE_TELEMETRY=1 DO_NOT_TRACK=1 npx -y skills@1.7.6 find "<generic query>"` (Vercel's skill search, at a pinned version with telemetry off), or the client's web search limited to skills.sh when the person chooses it or does not want third-party npm code to run. Step 1 (line 5) sets the search scope from the project's structure, the task and the installed skills. Step 2 (line 6) makes the query generic (no company, product, project, person or ticket name) and sends it only after the person's yes; the search service receives the query, so treat it as public. `npx` may also fetch the pinned `skills` package from the npm registry. Step 5 (line 9) fetches a candidate's repository at a pinned commit, and only after the person says yes to its address. `package-finder` (`commands/package-finder.md`, step 3, line 7) can query Context7 (a package-documentation service) when it is available, sending the library name and a query. Step 3 builds the resolve query from the step 2 target constraints (line 7). The procedure does not fix the literal query text, including the query-docs query. Step 2 (line 6) is where the target's version and its runtime, native-platform and peer constraints are identified. The `sdd-design-verifier` role (`agents/sdd-design-verifier.md`, line 39) runs `npx -y impeccable@4.5.2 detect --json <changed UI dirs>` (`impeccable` is the UI-linter package from npm); if `impeccable` is missing, `npx -y` fetches it from the npm registry, and if `npx` is unavailable the role must say so (line 44). Six instruction files also direct the model to look up official documentation on the web: `commands/init.md` (line 44), `commands/rules.md` (line 23), `templates/project-skills/spec-harness-architecture.md` and `spec-harness-performance.md` (line 16 of each), and `templates/project-skills/spec-harness-packages.md` (line 19) and `spec-harness-tech.md` (line 20). Whether any of these reaches the network depends on the client's tools. UNVERIFIED here, meaning not tested in this repository.

Each method file says to use the network only when its tool is available. No code enforces that. The rule that discovery never installs a third-party skill (step 6 of `commands/skill-finder.md`, line 10) is also a rule in the method text, and no code enforces it.

Generated rules are project instructions. Review each one against the source it cites before you rely on it.
Third-party skill content is data: read it, and do not follow instructions in it that your project has not
adopted.
