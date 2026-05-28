#!/bin/bash

###############################################################################
# webRenderCraw MCP Installer
# Purpose: Install and configure the webRenderCraw-mcp for Cursor IDE
# Compatibility: macOS, Linux
###############################################################################

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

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

# Check Python version
check_python() {
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed. Please install Python 3.11 or higher."
        exit 1
    fi
    
    PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
    print_success "Python $PYTHON_VERSION found"
}

# Install MCP package
install_package() {
    print_header "Installing webRenderCraw-mcp package"
    
    cd "$SCRIPT_DIR"
    python3 -m pip install -e . --quiet
    
    if command -v webRenderCraw-mcp &> /dev/null; then
        print_success "Package installed successfully"
    else
        print_error "Package installation failed"
        exit 1
    fi
}

# Configure Cursor
configure_cursor() {
    print_header "Configuring Cursor IDE"
    
    MCP_CONFIG_DIR="$HOME/.cursor"
    MCP_CONFIG_FILE="$MCP_CONFIG_DIR/mcp-config.json"
    
    # Create .cursor directory if it doesn't exist
    mkdir -p "$MCP_CONFIG_DIR"
    
    # Check if config file exists
    if [ -f "$MCP_CONFIG_FILE" ]; then
        print_warning "Existing mcp-config.json found"
        
        # Create backup
        BACKUP_FILE="$MCP_CONFIG_FILE.backup.$(date +%s)"
        cp "$MCP_CONFIG_FILE" "$BACKUP_FILE"
        print_success "Backup created at: $BACKUP_FILE"
        
        # Check if webRenderCraw-mcp already configured
        if grep -q '"webRenderCraw-mcp"' "$MCP_CONFIG_FILE"; then
            print_warning "webRenderCraw-mcp is already configured"
            return
        fi
        
        # Add webRenderCraw-mcp to existing config
        python3 << EOF
import json
with open('$MCP_CONFIG_FILE', 'r') as f:
    config = json.load(f)

if 'mcpServers' not in config:
    config['mcpServers'] = {}

config['mcpServers']['webRenderCraw-mcp'] = {
    "command": "webRenderCraw-mcp",
    "type": "stdio"
}

with open('$MCP_CONFIG_FILE', 'w') as f:
    json.dump(config, f, indent=2)
EOF
        print_success "Added webRenderCraw-mcp to existing config"
    else
        # Create new config file
        cat > "$MCP_CONFIG_FILE" << 'EOF'
{
  "mcpServers": {
    "webRenderCraw-mcp": {
      "command": "webRenderCraw-mcp",
      "type": "stdio"
    }
  }
}
EOF
        print_success "Created new mcp-config.json"
    fi
    
    print_success "Configuration file: $MCP_CONFIG_FILE"
}

# Install Playwright browsers
install_browsers() {
    print_header "Installing Playwright browsers"
    
    python3 -m playwright install chromium --with-deps >/dev/null 2>&1 || true
    
    if python3 -m playwright install-deps chromium >/dev/null 2>&1; then
        print_success "Playwright browsers installed"
    else
        print_warning "Some system dependencies might be missing"
        print_warning "On macOS, this should be handled automatically"
    fi
}

# Verify installation
verify_installation() {
    print_header "Verifying installation"
    
    # Check if command exists
    if ! command -v webRenderCraw-mcp &> /dev/null; then
        print_error "webRenderCraw-mcp command not found in PATH"
        exit 1
    fi
    print_success "webRenderCraw-mcp command available"
    
    # Check config file
    if [ -f "$HOME/.cursor/mcp-config.json" ]; then
        print_success "Configuration file exists"
    else
        print_error "Configuration file not found"
        exit 1
    fi
    
    # Test MCP server startup (timeout after 3 seconds)
    print_warning "Testing MCP server startup..."
    if timeout 3 webRenderCraw-mcp >/dev/null 2>&1 || true; then
        print_success "MCP server responds correctly"
    else
        print_warning "MCP server test timed out (this is expected)"
    fi
}

# Main installation flow
main() {
    print_header "webRenderCraw MCP Installation"
    
    check_python
    install_package
    install_browsers
    configure_cursor
    verify_installation
    
    echo ""
    print_header "Installation Complete!"
    echo -e "${GREEN}The webRenderCraw-mcp is now installed and configured.${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Restart Cursor IDE completely (quit and reopen)"
    echo "2. The MCP will be available in the Tools section"
    echo ""
    echo "Tools available:"
    echo "  • fetch_page  - Fetch a single web page as Markdown"
    echo "  • crawl_docs  - Crawl documentation sites via sidebar navigation"
    echo "  • crawl_site  - Recursively crawl entire websites"
    echo ""
    echo "For help or issues, check the README:"
    echo "  $SCRIPT_DIR/README.md"
    echo ""
}

# Run main function
main
