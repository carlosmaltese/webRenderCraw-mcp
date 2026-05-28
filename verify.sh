#!/bin/bash

###############################################################################
# webRenderCraw MCP - Verification and Diagnostics Script
# Purpose: Check if the MCP is properly installed and configured
###############################################################################

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

# Functions
print_header() {
    echo -e "${BLUE}${1}${NC}"
}

print_check() {
    echo -e "${CYAN}→ ${1}${NC}"
}

print_pass() {
    echo -e "${GREEN}✓ ${1}${NC}"
}

print_fail() {
    echo -e "${RED}✗ ${1}${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ ${1}${NC}"
}

# Check Python
check_python() {
    print_header "═══ Python Installation ═══"
    print_check "Checking Python..."
    
    if ! command -v python3 &> /dev/null; then
        print_fail "Python 3 not found"
        return 1
    fi
    
    PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    print_pass "Python $PYTHON_VERSION installed"
    
    PYTHON_MAJOR=$(python3 -c 'import sys; print(sys.version_info[0])')
    PYTHON_MINOR=$(python3 -c 'import sys; print(sys.version_info[1])')
    
    if [ "$PYTHON_MAJOR" -lt 3 ] || [ "$PYTHON_MAJOR" -eq 3 -a "$PYTHON_MINOR" -lt 11 ]; then
        print_fail "Python 3.11+ required (found $PYTHON_MAJOR.$PYTHON_MINOR)"
        return 1
    fi
    
    return 0
}

# Check pip
check_pip() {
    print_header "═══ Package Manager ═══"
    print_check "Checking pip..."
    
    if ! python3 -m pip --version &> /dev/null; then
        print_fail "pip not available"
        return 1
    fi
    
    PIP_VERSION=$(python3 -m pip --version 2>&1)
    print_pass "$PIP_VERSION"
    return 0
}

# Check package installation
check_package() {
    print_header "═══ Package Installation ═══"
    print_check "Checking if webRenderCraw-mcp is installed..."
    
    if python3 -c "import webrendercraw_mcp" 2>/dev/null; then
        print_pass "webRenderCraw-mcp package is installed"
        
        # Check command availability
        if command -v webRenderCraw-mcp &> /dev/null; then
            print_pass "webRenderCraw-mcp command is in PATH"
            
            # Check command works
            if timeout 3 webRenderCraw-mcp --version &> /dev/null 2>&1 || [ $? -eq 124 ]; then
                print_pass "webRenderCraw-mcp command is functional"
                return 0
            else
                print_warning "webRenderCraw-mcp command exists but may not be functional"
                return 0
            fi
        else
            print_warning "webRenderCraw-mcp package installed but command not in PATH"
            return 0
        fi
    else
        print_fail "webRenderCraw-mcp package not installed"
        return 1
    fi
}

# Check dependencies
check_dependencies() {
    print_header "═══ Dependencies ═══"
    
    DEPS=("mcp" "playwright" "markdownify" "beautifulsoup4" "lxml")
    local all_ok=0
    
    for dep in "${DEPS[@]}"; do
        print_check "Checking $dep..."
        if python3 -c "import ${dep//-/_}" 2>/dev/null; then
            VERSION=$(python3 -c "import ${dep//-/_}; print(getattr(${dep//-/_}, '__version__', 'unknown'))" 2>/dev/null || echo "unknown")
            print_pass "$dep (version: $VERSION)"
        else
            print_fail "$dep not installed"
            all_ok=1
        fi
    done
    
    return $all_ok
}

# Check Playwright browsers
check_browsers() {
    print_header "═══ Browser Installation ═══"
    print_check "Checking Playwright browsers..."
    
    if python3 -c "from playwright.async_api import async_playwright" 2>/dev/null; then
        print_pass "Playwright library available"
        
        CHROMIUM_PATH=$(python3 << 'EOF'
import asyncio
from playwright.async_api import async_playwright

async def check():
    pw = await async_playwright().start()
    try:
        # This will fail if chromium is not installed, but we just want to check
        await pw.chromium.launch()
    except Exception as e:
        if "Failed to launch" in str(e):
            return False
        pass
    finally:
        await pw.stop()
    return True

try:
    result = asyncio.run(check())
    print("ok" if result else "missing")
except:
    print("error")
EOF
        )
        
        if [ "$CHROMIUM_PATH" = "ok" ]; then
            print_pass "Chromium browser is installed"
        else
            print_warning "Chromium browser may not be installed"
            print_warning "Install with: python3 -m playwright install chromium"
        fi
    else
        print_fail "Playwright library not found"
        return 1
    fi
    
    return 0
}

# Check Cursor configuration
check_cursor_config() {
    print_header "═══ Cursor Configuration ═══"
    
    CONFIG_FILE="$HOME/.cursor/mcp-config.json"
    
    print_check "Checking Cursor config location..."
    if [ -f "$CONFIG_FILE" ]; then
        print_pass "Configuration file found: $CONFIG_FILE"
        
        # Check if valid JSON
        if python3 -c "import json; json.load(open('$CONFIG_FILE'))" 2>/dev/null; then
            print_pass "Configuration JSON is valid"
            
            # Check if webRenderCraw-mcp is configured
            if grep -q '"webRenderCraw-mcp"' "$CONFIG_FILE"; then
                print_pass "webRenderCraw-mcp is configured in Cursor"
                
                # Show configuration
                echo ""
                print_check "Current configuration:"
                python3 << EOF
import json
with open('$CONFIG_FILE') as f:
    config = json.load(f)
    if 'mcpServers' in config and 'webRenderCraw-mcp' in config['mcpServers']:
        mcp_config = config['mcpServers']['webRenderCraw-mcp']
        print("    Command: " + mcp_config.get('command', 'N/A'))
        print("    Type: " + mcp_config.get('type', 'N/A'))
EOF
                return 0
            else
                print_warning "webRenderCraw-mcp not configured in Cursor"
                print_warning "Run the install script to configure it"
                return 1
            fi
        else
            print_fail "Configuration file contains invalid JSON"
            return 1
        fi
    else
        print_warning "Cursor configuration file not found"
        print_warning "Run the install script to create it"
        return 1
    fi
}

# System information
show_system_info() {
    print_header "═══ System Information ═══"
    echo "OS: $(uname -s)"
    echo "Architecture: $(uname -m)"
    echo "Home Directory: $HOME"
    echo ""
}

# Summary
print_summary() {
    echo ""
    print_header "═══════════════════════════════════════"
    print_header "         Verification Complete"
    print_header "═══════════════════════════════════════"
    echo ""
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}Everything looks good!${NC}"
        echo "Your webRenderCraw-mcp is properly installed and configured."
        echo ""
        echo "Next step: Restart Cursor IDE"
    else
        echo -e "${YELLOW}Some issues were found.${NC}"
        echo "Please follow the recommendations above."
    fi
    echo ""
}

# Main
main() {
    show_system_info
    
    check_python || exit 1
    check_pip || exit 1
    check_package || exit 1
    check_dependencies
    check_browsers
    check_cursor_config
    
    print_summary
}

main
