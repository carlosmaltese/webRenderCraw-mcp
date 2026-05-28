#!/bin/bash

###############################################################################
# webRenderCraw MCP Uninstaller
# Purpose: Remove webRenderCraw-mcp from Cursor IDE and system
###############################################################################

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Functions
print_header() {
    echo -e "${BLUE}===============================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}===============================================${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Ask for confirmation
confirm() {
    local prompt="$1"
    local response
    read -p "$(echo -e ${YELLOW}${prompt}${NC})" response
    case "$response" in
        [yY][eE][sS]|[yY])
            return 0
            ;;
        *)
            return 1
            ;;
    esac
}

# Main uninstallation flow
main() {
    print_header "webRenderCraw MCP Uninstaller"
    
    echo "This will remove:"
    echo "  • webRenderCraw-mcp Python package"
    echo "  • Cursor IDE configuration entry"
    echo ""
    
    if ! confirm "Continue with uninstallation? (y/n) "; then
        print_warning "Uninstallation cancelled"
        exit 0
    fi
    
    # Remove package
    print_header "Removing package"
    if pip uninstall -y webRenderCraw-mcp >/dev/null 2>&1; then
        print_success "Package removed"
    else
        print_warning "Package was not installed"
    fi
    
    # Remove from Cursor config
    print_header "Removing from Cursor configuration"
    
    MCP_CONFIG_FILE="$HOME/.cursor/mcp-config.json"
    
    if [ -f "$MCP_CONFIG_FILE" ]; then
        # Create backup
        BACKUP_FILE="$MCP_CONFIG_FILE.backup.$(date +%s)"
        cp "$MCP_CONFIG_FILE" "$BACKUP_FILE"
        print_success "Backup created at: $BACKUP_FILE"
        
        # Remove webRenderCraw-mcp entry
        if grep -q '"webRenderCraw-mcp"' "$MCP_CONFIG_FILE"; then
            python3 << EOF
import json
with open('$MCP_CONFIG_FILE', 'r') as f:
    config = json.load(f)

if 'mcpServers' in config and 'webRenderCraw-mcp' in config['mcpServers']:
    del config['mcpServers']['webRenderCraw-mcp']
    with open('$MCP_CONFIG_FILE', 'w') as f:
        json.dump(config, f, indent=2)
EOF
            print_success "Removed from Cursor configuration"
        else
            print_warning "webRenderCraw-mcp not found in Cursor configuration"
        fi
    else
        print_warning "Cursor configuration file not found"
    fi
    
    echo ""
    print_header "Uninstallation Complete!"
    echo -e "${GREEN}webRenderCraw-mcp has been successfully removed.${NC}"
    echo ""
    echo "If you want to reinstall later, run:"
    echo "  ./install.sh"
    echo ""
}

main
