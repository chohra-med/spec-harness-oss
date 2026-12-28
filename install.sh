#!/usr/bin/env bash
# One-command Spec Harness staging installer (no npm or Node required).
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/chohra-med/spec-harness-oss/main/install.sh | bash -s -- . integrate
#   SPEC_HARNESS_REF=v0.8.0 curl -fsSL https://raw.githubusercontent.com/chohra-med/spec-harness-oss/v0.8.0/install.sh | bash -s -- . integrate
set -euo pipefail

REF="${SPEC_HARNESS_REF:-main}"
REPO_URL="https://github.com/chohra-med/spec-harness-oss.git"

if [ "$#" -eq 0 ]; then
  set -- . integrate
fi

if [ -n "${SPEC_HARNESS_LOCAL_SOURCE:-}" ]; then
  exec "$SPEC_HARNESS_LOCAL_SOURCE/bin/spec-harness" init "$@"
fi

command -v git >/dev/null 2>&1 || { echo "error: git is required" >&2; exit 1; }
command -v bash >/dev/null 2>&1 || { echo "error: bash is required" >&2; exit 1; }

TMP="$(mktemp -d "${TMPDIR:-/tmp}/spec-harness-install.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT

git clone --quiet --depth 1 --branch "$REF" "$REPO_URL" "$TMP"
"$TMP/bin/spec-harness" init "$@"
