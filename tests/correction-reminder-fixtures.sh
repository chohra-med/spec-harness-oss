#!/usr/bin/env bash
# hooks/correction-reminder.py: the optional Claude Code prompt hook for the learning loop.
# Drives the real script with UserPromptSubmit JSON on stdin. Covers: one line for each listed correction,
# no output for the listed ordinary requests, questions, quoted text, code, long pastes and slash commands, exit 0
# and no output on bad input, a line under 60 words that names .memory/80-feedback.md, and a source that
# opens no file and starts no process. Controls: a mutant that always fires and a mutant that never
# fires must each turn a group red. commands/learn.md must name the hook, the pending mark, the lesson
# list and the use log.
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
# shellcheck source=lib/portable.sh
. "$ROOT/tests/lib/portable.sh"
require_tools bash
require_python311
TMP="$(mktemp -d "${TMPDIR:-/tmp}/sh-correction.XXXXXX")" || exit 1
trap 'rm -rf "$TMP"' EXIT

python3 -I -B - "$ROOT" "$TMP" <<'PY'
import json, re, subprocess, sys
from pathlib import Path

harness, tmp = Path(sys.argv[1]), Path(sys.argv[2])
real = harness / "hooks/correction-reminder.py"
START = "This reads as a correction."
failures = []


def run(hook, text):
    p = subprocess.run([sys.executable, "-I", "-B", str(hook)], input=text, capture_output=True, text=True, timeout=20)
    return p.returncode, p.stdout


def prompt(text):
    return json.dumps({"hook_event_name": "UserPromptSubmit", "prompt": text})


MUST_FIRE = [
    "you forgot the tests again",
    "I told you to keep the old file",
    "I already said no new dependency for this ticket",
    "That's not what I asked for, put it in a table",
    "that's wrong, the default is ten",
    "Why did you delete the old notes?",
    "it's still not working after your fix",
    "stop asking me to confirm every small step",
    "you did it again, the file went to the wrong folder",
    "same mistake again with the file names",
    "how many times do I need to say full paths",
    "u keep forgeting the summary",
    "why didnt you run the check first",
    "again?? the plan came as plain text",
    "I didn't ask you to change the settings",
    "you should have asked before deleting it",
    "> the session said it was done\nyou forgot the tests",
    "please stop adding icons to the titles",
    "please don't do that again",
    "how many more times must I ask for the short version",
    "how many times I have to tell you this",
    "how many times have I told you to use full paths",
]
MUST_NOT_FIRE = [
    "fix the login bug",
    "run it again",
    "check that again please",
    "Fix it and run the tests again.",
    "can you keep running the tests in the background?",
    "Please write the summary for this change",
    "Why does the build fail?",
    "What's wrong with the first screen? fix that",
    "Please run the full suite again and tell me if anything is still failing.",
    "Is the report still not ready?",
    "If you didn't change the settings, leave them as they are.",
    "Make sure you never share it without my yes.",
    "Why did you choose this library over the other one?",
    "Fix this mistake in the translation file.",
    "Stop the server, then start it again",
    "Did you save it already?",
    "Thanks, that's right.",
    "/sdd add a settings screen",
    "/sdd fix what you forgot again",
    "How many times does the loop run?",
    "How many times did I run the migration today?",
    "How many times should we retry the request?",
    "Should we stop using the old client?",
    'Add a message that says "you forgot your password" on the sign-in screen',
    "Every time you open a page, check the footer",
    "> you forgot the tests\nplease summarise this review comment",
    "Summarise this log:\n```\nERROR: you missed a required field\n```",
    "Read this pasted brief and plan it:\n" + "word " * 450 + "\nyou forgot the tests",
]
BAD = ["not json", "", json.dumps({"prompt": 42}), json.dumps(["list"]), json.dumps({})]


def group_fire(hook):
    bad = []
    for text in MUST_FIRE:
        code, out = run(hook, prompt(text))
        lines = [l for l in out.split("\n") if l]
        if code != 0 or len(lines) != 1 or not lines[0].startswith(START):
            bad.append(text)
    return bad


def group_quiet(hook):
    bad = []
    for text in MUST_NOT_FIRE:
        code, out = run(hook, prompt(text))
        if code != 0 or out != "":
            bad.append(text[:60])
    for text in BAD:
        code, out = run(hook, text)
        if code != 0 or out != "":
            bad.append("bad input: " + text[:30])
    return bad


def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ("" if ok else " " + str(detail)))
    if not ok:
        failures.append(name)


bad = group_fire(real)
check("every listed correction adds exactly one reminder line (%d prompts)" % len(MUST_FIRE), not bad, bad)
bad = group_quiet(real)
check("the listed ordinary requests and bad input print nothing and exit 0 (%d inputs)" % (len(MUST_NOT_FIRE) + len(BAD)), not bad, bad)

_, out = run(real, prompt("you forgot the tests again"))
line = out.strip()
check("the line is under 60 words and names .memory/80-feedback.md, the pending mark and no rule change",
      len(line.split()) < 60 and '".memory/80-feedback.md"' in line and '"Status: pending"' in line and "Change no rule now" in line, line)

source = real.read_text()
check("the source opens no file and starts no process",
      not re.search(r"\bopen\(|subprocess|os\.system|socket|urllib|http|import os\b", source))
check("the source carries no personal path and no em dash",
      not re.search(r"/Users/|/home/|[A-Z]:\\\\", source) and chr(0x2014) not in source)

always = tmp / "always.py"
always.write_text(source.replace("if is_correction(prompt):", "if True:"))
never = tmp / "never.py"
never.write_text(source.replace("if is_correction(prompt):", "if False:"))
check("control: a hook that always fires turns the quiet group red",
      "if True:" in always.read_text() and bool(group_quiet(always)))
check("control: a hook that never fires turns the fire group red",
      "if False:" in never.read_text() and bool(group_fire(never)))

learn = (harness / "commands/learn.md").read_text()
needles = ["hooks/correction-reminder.py", "Status: pending", "learning/lessons/LESSONS.md", "learning/lessons/uses.md",
           "Change no rule at that moment", "does not install or register it", "| L01 | EXAMPLE: ",
           "adds two lines to its own `AGENTS.md`", "- At the start of every ticket, read `learning/lessons/LESSONS.md`"]
missing = [n for n in needles if n not in learn]
check("commands/learn.md names the hook, the pending mark, the lesson list and the use log", not missing, missing)

if failures:
    print("RED: %d correction reminder check(s) failed" % len(failures))
    sys.exit(1)
print("GREEN: correction reminder hook")
PY
