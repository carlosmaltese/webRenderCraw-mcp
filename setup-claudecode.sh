#!/bin/bash

###############################################################################
# webRenderCraw MCP — Claude Code Installer
# Purpose: Install the MCP server and register it with Claude Code
# Compatibility: macOS, Linux
###############################################################################

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
BOLD='\033[1m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SCRIPT_DIR/.venv"
MCP_NAME="webRenderCraw-mcp"

print_header() { echo -e "\n${BLUE}${BOLD}═══ $1 ═══${NC}\n"; }
print_ok()     { echo -e "${GREEN}✓ $1${NC}"; }
print_warn()   { echo -e "${YELLOW}⚠ $1${NC}"; }
print_err()    { echo -e "${RED}✗ $1${NC}"; }

# ── Step 1: Python ──────────────────────────────────────────────────────────
print_header "Checking Python"

PYTHON=""
for candidate in python3.13 python3.12 python3.11 python3; do
    if command -v "$candidate" &>/dev/null; then
        ver=$("$candidate" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
        major=$(echo "$ver" | cut -d. -f1)
        minor=$(echo "$ver" | cut -d. -f2)
        if [ "$major" -ge 3 ] && [ "$minor" -ge 11 ]; then
            PYTHON="$candidate"
            print_ok "Found $candidate ($ver)"
            break
        fi
    fi
done

if [ -z "$PYTHON" ]; then
    print_err "Python 3.11+ is required but not found."
    exit 1
fi

# ── Step 2: Virtual environment ─────────────────────────────────────────────
print_header "Setting up virtual environment"

if [ -d "$VENV_DIR" ]; then
    if "$VENV_DIR/bin/python" --version &>/dev/null; then
        print_ok "Existing venv is healthy"
    else
        print_warn "Existing venv is broken — recreating"
        rm -rf "$VENV_DIR"
        "$PYTHON" -m venv "$VENV_DIR"
        print_ok "Created fresh venv"
    fi
else
    "$PYTHON" -m venv "$VENV_DIR"
    print_ok "Created venv at $VENV_DIR"
fi

# ── Step 3: Install package ─────────────────────────────────────────────────
print_header "Installing $MCP_NAME"

"$VENV_DIR/bin/pip" install --upgrade pip --quiet 2>/dev/null
"$VENV_DIR/bin/pip" install -e "$SCRIPT_DIR" --quiet

if [ -f "$VENV_DIR/bin/$MCP_NAME" ]; then
    print_ok "Package installed — command: $VENV_DIR/bin/$MCP_NAME"
else
    print_err "Installation failed — $MCP_NAME binary not found"
    exit 1
fi

# ── Step 4: Playwright Chromium ─────────────────────────────────────────────
print_header "Installing Playwright Chromium"

"$VENV_DIR/bin/python" -m playwright install chromium 2>&1 | tail -1
print_ok "Chromium browser ready"

# ── Step 5: Register with Claude Code ───────────────────────────────────────
print_header "Registering with Claude Code"

MCP_CMD="$VENV_DIR/bin/$MCP_NAME"

if command -v claude &>/dev/null; then
    # Check current scope preference
    echo -e "Choose scope:"
    echo -e "  ${BOLD}1${NC}) local   — only you, only this project (default)"
    echo -e "  ${BOLD}2${NC}) user    — only you, all projects"
    echo -e "  ${BOLD}3${NC}) project — shared via .mcp.json (team)"
    echo ""
    read -p "$(echo -e "${YELLOW}Select [1/2/3]:${NC} ")" scope_choice

    case "$scope_choice" in
        2) SCOPE="user" ;;
        3) SCOPE="project" ;;
        *)  SCOPE="local" ;;
    esac

    # Remove existing entry if present
    claude mcp remove "$MCP_NAME" 2>/dev/null || true

    claude mcp add --scope "$SCOPE" "$MCP_NAME" -- "$MCP_CMD"
    print_ok "Registered $MCP_NAME (scope: $SCOPE)"
else
    print_warn "Claude Code CLI not found in PATH"
    echo ""
    echo -e "  Run this command manually once 'claude' is available:\n"
    echo -e "  ${BOLD}claude mcp add $MCP_NAME -- $MCP_CMD${NC}"
    echo ""
    echo -e "  Or use add-json:\n"
    echo -e "  ${BOLD}claude mcp add-json $MCP_NAME '{\"type\":\"stdio\",\"command\":\"$MCP_CMD\",\"args\":[]}'${NC}"
    echo ""
fi

# ── Done ────────────────────────────────────────────────────────────────────
print_header "Installation Complete"

echo -e "${GREEN}${BOLD}$MCP_NAME is ready for Claude Code!${NC}"
echo ""
echo "Available tools:"
echo "  • fetch_page(url)               — Single page → Markdown"
echo "  • crawl_docs(url, max_pages)    — Documentation site via sidebar"
echo "  • crawl_site(url, max_pages)    — Recursive full-site crawl"
echo "  • fetch_page_with_images(url)   — Page + download images"
echo "  • crawl_docs_with_images(url)   — Docs + download images"
echo ""
echo "Command path:"
echo "  $MCP_CMD"
echo ""
echo "Quick test in Claude Code:"
echo '  /mcp                              ← verify server is connected'
echo '  "Fetch https://example.com"       ← test a page fetch'
echo ""
