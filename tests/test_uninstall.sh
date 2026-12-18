#!/usr/bin/env bash
# Test: when /usr/local/bin/mdread exists but cannot be removed (non-root, no sudo),
# uninstall.sh must NOT claim that no installation was found.
set -u
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BIN=/usr/local/bin/mdread
SANDBOX="$(mktemp -d)"
chmod 755 "$SANDBOX"

# Ensure the dummy binary exists (the bug only shows when it exists but cannot be removed)
CREATED_DUMMY=0
if [ ! -f "$BIN" ]; then
    echo "dummy" > "$BIN"
    CREATED_DUMMY=1
fi
cleanup() {
    rm -rf "$SANDBOX"
    [ "$CREATED_DUMMY" -eq 1 ] && rm -f "$BIN"
}
trap cleanup EXIT

# Run a copy of the script from the sandbox so the unprivileged test user
# does not need read access to the repository directory (e.g. under /home).
cp "$REPO_ROOT/uninstall.sh" "$SANDBOX/uninstall.sh"
chmod 755 "$SANDBOX/uninstall.sh"

# Build a minimal PATH containing bash but not sudo
mkdir -p "$SANDBOX"
ln -sf "$(command -v bash)" "$SANDBOX/bash"

out="$(setpriv --reuid=65534 --regid=65534 --clear-groups env -i HOME=/tmp PATH="$SANDBOX" "$SANDBOX/uninstall.sh" 2>&1)"

if echo "$out" | grep -q "could not be removed"; then
    echo "PASS: uninstall.sh reports the installation as found-but-unremovable"
elif echo "$out" | grep -q "No installation of mdread was found."; then
    echo "FAIL: uninstall.sh still reports 'No installation of mdread was found.'"
    exit 1
else
    echo "FAIL: unexpected output"
    echo "$out"
    exit 1
fi
