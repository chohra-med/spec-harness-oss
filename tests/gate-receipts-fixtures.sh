#!/usr/bin/env bash
# Resumable gate receipts (docs/rfcs/0015-resumable-gate-receipts.md): the role verdict reader, the
# candidate fingerprint, the next missing gate, the guarded receipt write and the sources of one stage.
# The cases live in tests/tools/gate-receipts/ and use throwaway repositories only.
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
# shellcheck source=lib/portable.sh
. "$ROOT/tests/lib/portable.sh"
require_tools git
require_python311
failures=0

# Isolated mode leaves both folders off sys.path, so the program names them itself.
for name in gate_verdict candidate_identity run_receipts record_gate stage_sources; do
  if python3 -I -B - "$ROOT" "test_$name" <<'PY'
import sys
import unittest
root, module = sys.argv[1:]
sys.path[:0] = [root + '/bin', root + '/tests/tools/gate-receipts']
result = unittest.main(module=module, argv=[module], exit=False).result
sys.exit(0 if result.testsRun and result.wasSuccessful() else 1)
PY
  then
    printf 'PASS: %s\n' "$name"
  else
    printf 'FAIL: %s\n' "$name"
    failures=$((failures + 1))
  fi
done

# The stage reader works on this repository from another directory, with Python in isolated mode.
if (cd / && python3 -I -B "$ROOT/bin/sh_stage_sources.py" "$ROOT" verify) | grep -q '"agents/sdd-verifier.md"'; then
  echo 'PASS: stage sources of this repository'
else
  echo 'FAIL: stage sources of this repository'
  failures=$((failures + 1))
fi

[ "$failures" -eq 0 ] || exit 1
echo 'gate receipts: all checks passed'
