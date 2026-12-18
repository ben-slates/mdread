#!/usr/bin/env bash
# ==============================================================================
# mdread Installer - Installs mdread CLI Markdown Reader for any user / system
# ==============================================================================

set -e

# ANSI Color codes
BOLD="\033[1m"
GREEN="\033[0;32m"
CYAN="\033[0;36m"
YELLOW="\033[1;33m"
RED="\033[0;31m"
RESET="\033[0m"

echo -e "${BOLD}${CYAN}"
echo "================================================="
echo "        mdread CLI Installer & Setup             "
echo "================================================="
echo -e "${RESET}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BINARY_SOURCE="$SCRIPT_DIR/mdread"
REQUIREMENTS_FILE="$SCRIPT_DIR/requirements.txt"

if [ ! -f "$BINARY_SOURCE" ]; then
    echo -e "${RED}[ERROR] Source binary '$BINARY_SOURCE' not found!${RESET}"
    exit 1
fi

if [ ! -f "$REQUIREMENTS_FILE" ]; then
    echo -e "${RED}[ERROR] Requirements file '$REQUIREMENTS_FILE' not found!${RESET}"
    exit 1
fi

# 1. Check Python 3
echo -e "${BOLD}--> [1/4] Checking Python 3...${RESET}"
if ! command -v python3 >/dev/null 2>&1; then
    echo -e "${RED}[ERROR] Python 3 is not installed.${RESET}"
    echo "Please install Python 3 (e.g. 'sudo apt install python3' or 'brew install python3') and rerun this script."
    exit 1
fi
PYTHON_VERSION=$(python3 --version 2>&1)
echo -e "    ${GREEN}Found:${RESET} $PYTHON_VERSION"

if ! python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)'; then
    echo -e "${RED}[ERROR] Python 3.11 or newer is required by the pinned dependencies.${RESET}"
    exit 1
fi

# 2. Check and Install dependencies (rich & textual)
echo -e "\n${BOLD}--> [2/4] Checking Python dependencies (rich & textual)...${RESET}"

# Read package metadata only; never import third-party packages in this script.
check_system_deps() {
    python3 - <<'PY' >/dev/null 2>&1
import sys
from importlib.metadata import PackageNotFoundError, version


def version_at_least(name, minimum):
    try:
        parts = version(name).split(".")
        current = (int(parts[0]), int(parts[1]) if len(parts) > 1 else 0)
    except (PackageNotFoundError, ValueError):
        return False
    return current >= minimum


if not version_at_least("rich", (13, 0)) or not version_at_least("textual", (0, 50)):
    sys.exit(1)
PY
}

USE_VENV=0
DATA_DIR=""
VENV_DIR=""

if check_system_deps; then
    echo -e "    ${GREEN}[OK] 'rich' and 'textual' are available via system Python.${RESET}"
elif [ "$EUID" -eq 0 ]; then
    echo -e "${RED}[ERROR] Running as root but python3-rich/python3-textual are not installed.${RESET}"
    echo "Refusing to install Python packages with pip into the system interpreter."
    echo "Install them with your system package manager first, for example:"
    echo -e "    ${BOLD}sudo apt install python3-rich python3-textual${RESET}"
    echo "Or run ./install.sh as a normal user to use a private virtual environment."
    exit 1
else
    DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/mdread"
    VENV_DIR="$DATA_DIR/venv"
    mkdir -p "$DATA_DIR"
    echo -e "    ${YELLOW}System dependencies are missing; using a private virtual environment.${RESET}"
    if [ ! -x "$VENV_DIR/bin/python3" ]; then
        echo "    Creating virtual environment at: $VENV_DIR"
        if ! python3 -m venv "$VENV_DIR"; then
            echo -e "${RED}[ERROR] Could not create a virtual environment.${RESET}"
            echo "Install the python3-venv package, or install your distribution's python3-rich and python3-textual packages and rerun."
            exit 1
        fi
    fi
    echo "    Installing hash-pinned dependencies into the private virtual environment..."
    if ! "$VENV_DIR/bin/python3" -m pip install \
        --disable-pip-version-check \
        --no-input \
        --require-hashes \
        --only-binary=:all: \
        -r "$REQUIREMENTS_FILE"; then
        echo -e "${RED}[ERROR] Failed to install hash-pinned dependencies.${RESET}"
        echo "Check your network connection and the pinned requirements in requirements.txt."
        exit 1
    fi
    USE_VENV=1
fi

# 3. Determine Installation Destination
echo -e "\n${BOLD}--> [3/4] Installing executable...${RESET}"
if [ "$EUID" -eq 0 ]; then
    # Running as root: System-wide install for ALL users
    INSTALL_DIR="/usr/local/bin"
    echo -e "    Installing system-wide to: ${CYAN}$INSTALL_DIR${RESET}"
else
    # Running as normal user
    INSTALL_DIR="$HOME/.local/bin"
    mkdir -p "$INSTALL_DIR"
    echo -e "    Installing to user bin: ${CYAN}$INSTALL_DIR${RESET}"
fi

TARGET="$INSTALL_DIR/mdread"
if [ "$USE_VENV" -eq 1 ]; then
    cp "$BINARY_SOURCE" "$DATA_DIR/mdread"
    chmod +x "$DATA_DIR/mdread"
    VENV_PYTHON_QUOTED=$(printf '%q' "$VENV_DIR/bin/python3")
    DATA_SCRIPT_QUOTED=$(printf '%q' "$DATA_DIR/mdread")
    printf '#!/bin/sh\nexec %s %s "$@"\n' "$VENV_PYTHON_QUOTED" "$DATA_SCRIPT_QUOTED" > "$TARGET"
    chmod +x "$TARGET"
    echo -e "    ${GREEN}[OK] Installed mdread to $DATA_DIR/mdread and launcher to $TARGET.${RESET}"
else
    cp "$BINARY_SOURCE" "$TARGET"
    chmod +x "$TARGET"
    echo -e "    ${GREEN}[OK] Copied mdread to $TARGET and made executable.${RESET}"
fi

# Warn if a different copy would run instead of this one
ACTIVE="$(command -v mdread || true)"
if [ -n "$ACTIVE" ] && ! [ "$ACTIVE" -ef "$TARGET" ]; then
    echo -e "    ${YELLOW}[WARNING] 'mdread' runs $ACTIVE, not $TARGET.${RESET}"
    echo -e "    Remove or update that copy."
fi

# 4. Check PATH
echo -e "\n${BOLD}--> [4/4] Verifying PATH environment...${RESET}"
PATH_OK=0
IFS=':' read -ra ADDR <<< "$PATH"
for p in "${ADDR[@]}"; do
    if [ "$p" = "$INSTALL_DIR" ]; then
        PATH_OK=1
        break
    fi
done

if [ "$PATH_OK" -eq 1 ]; then
    echo -e "    ${GREEN}[OK] $INSTALL_DIR is already in your PATH!${RESET}"
else
    echo -e "    ${YELLOW}! Note: '$INSTALL_DIR' is not currently in your \$PATH.${RESET}"
    echo -e "    To use 'mdread' from anywhere, add this to your ${BOLD}~/.bashrc${RESET} or ${BOLD}~/.zshrc${RESET}:"
    echo -e "      ${BOLD}export PATH=\"$INSTALL_DIR:\$PATH\"${RESET}"
fi

# Verification
echo -e "\n${BOLD}${GREEN}================================================="
echo "      [DONE] mdread has been successfully installed!  "
echo "================================================="
echo -e "${RESET}"

echo -e "Quick test commands (click or copy to paste):"
echo -e "  mdread README.md"
echo -e "  mdread -c README.md"
echo -e "  mdread --help\n"
