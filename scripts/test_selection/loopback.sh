#!/bin/sh
# Local Linux runner for hosts with frequently changing network interfaces.
set -eu
cd "$(dirname "$0")/../.."
if ! command -v bwrap >/dev/null 2>&1; then
    echo "Für den isolierten Testlauf wird Bubblewrap benötigt." >&2
    exit 2
fi
mkdir -p .codex-artifacts
# Keep the fixture, Chromium, and its HA clients together on private loopback.
# Fail explicitly if the host disallows an unprivileged network namespace.
exec bwrap --unshare-net --cap-drop ALL --die-with-parent \
    --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp \
    --bind "$PWD/.codex-artifacts" "$PWD/.codex-artifacts" \
    --setenv THERMOTWIN_TEST_LOOPBACK 1 --setenv TMPDIR /tmp --setenv PYTHONDONTWRITEBYTECODE 1 \
    -- python -B -m scripts.test_selection "$@"
