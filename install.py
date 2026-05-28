#!/usr/bin/env python3
"""
webRenderCraw MCP Installation Script

Purpose: Install and configure the webRenderCraw-mcp for Cursor IDE
Compatibility: macOS, Linux, Windows
"""

import os
import sys
import json
import platform
import subprocess
import shutil
from pathlib import Path
from typing import Optional

# ANSI color codes
class Colors:
    HEADER = '\033[94m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_header(text: str) -> None:
    """Print a formatted header."""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}\n")


def print_success(text: str) -> None:
    """Print a success message."""
    print(f"{Colors.OKGREEN}✓ {text}{Colors.ENDC}")


def print_warning(text: str) -> None:
    """Print a warning message."""
    print(f"{Colors.WARNING}⚠ {text}{Colors.ENDC}")


def print_error(text: str) -> None:
    """Print an error message."""
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")


def print_info(text: str) -> None:
    """Print an info message."""
    print(f"{Colors.OKCYAN}ℹ {text}{Colors.ENDC}")


def check_python() -> None:
    """Check if Python version meets requirements."""
    print_header("Checking Python Installation")
    
    version_info = sys.version_info
    version_str = f"{version_info.major}.{version_info.minor}.{version_info.micro}"
    
    if version_info < (3, 11):
        print_error(f"Python 3.11+ required, but {version_str} found")
        sys.exit(1)
    
    print_success(f"Python {version_str} found")


def check_pip() -> None:
    """Check if pip is available."""
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "--version"],
            capture_output=True,
            check=True,
        )
        print_success("pip is available")
    except subprocess.CalledProcessError:
        print_error("pip is not available")
        sys.exit(1)


def install_package(script_dir: Path) -> None:
    """Install the webRenderCraw-mcp package."""
    print_header("Installing webRenderCraw-mcp Package")
    
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-e", str(script_dir), "--quiet"],
            check=True,
        )
        print_success("Package installed successfully")
    except subprocess.CalledProcessError as e:
        print_error(f"Package installation failed: {e}")
        sys.exit(1)
    
    # Verify installation
    try:
        result = subprocess.run(
            ["webRenderCraw-mcp", "--help"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            print_success("webRenderCraw-mcp command is available")
        else:
            print_warning("webRenderCraw-mcp command found but may not be fully functional")
    except FileNotFoundError:
        print_warning("webRenderCraw-mcp command not in PATH yet (will be available after restart)")


def get_cursor_config_path() -> Path:
    """Get the Cursor configuration directory path."""
    if platform.system() == "Darwin":
        # macOS
        return Path.home() / ".cursor"
    elif platform.system() == "Linux":
        # Linux
        config_home = os.getenv("XDG_CONFIG_HOME")
        if config_home:
            return Path(config_home) / "Cursor"
        return Path.home() / ".config" / "Cursor"
    else:
        # Windows or other
        app_data = os.getenv("APPDATA")
        if app_data:
            return Path(app_data) / "Cursor"
        return Path.home() / "AppData" / "Roaming" / "Cursor"


def configure_cursor() -> None:
    """Configure Cursor to use the webRenderCraw-mcp."""
    print_header("Configuring Cursor IDE")
    
    config_dir = get_cursor_config_path()
    config_file = config_dir / "mcp-config.json"
    
    # Create directory if it doesn't exist
    config_dir.mkdir(parents=True, exist_ok=True)
    print_success(f"Configuration directory ready: {config_dir}")
    
    mcp_config = {
        "command": "webRenderCraw-mcp",
        "type": "stdio"
    }
    
    if config_file.exists():
        print_warning("Existing mcp-config.json found")
        
        # Create backup
        backup_file = config_file.with_suffix(f".backup.{int(__import__('time').time())}.json")
        shutil.copy2(config_file, backup_file)
        print_success(f"Backup created: {backup_file}")
        
        # Load existing config
        try:
            with open(config_file, "r") as f:
                config = json.load(f)
        except json.JSONDecodeError:
            print_warning("Existing config is invalid, creating new one")
            config = {}
    else:
        config = {}
    
    # Ensure mcpServers key exists
    if "mcpServers" not in config:
        config["mcpServers"] = {}
    
    # Check if already configured
    if "webRenderCraw-mcp" in config["mcpServers"]:
        print_warning("webRenderCraw-mcp already configured")
    else:
        config["mcpServers"]["webRenderCraw-mcp"] = mcp_config
        print_info("Added webRenderCraw-mcp to configuration")
    
    # Write config file
    try:
        with open(config_file, "w") as f:
            json.dump(config, f, indent=2)
        print_success(f"Configuration saved to {config_file}")
    except IOError as e:
        print_error(f"Failed to write configuration: {e}")
        sys.exit(1)


def install_playwright_browsers() -> None:
    """Install Playwright browsers."""
    print_header("Installing Playwright Browsers")
    
    try:
        print_info("Installing Chromium browser...")
        subprocess.run(
            [sys.executable, "-m", "playwright", "install", "chromium"],
            check=False,
            capture_output=True,
        )
        print_success("Playwright browsers installed")
    except Exception as e:
        print_warning(f"Could not auto-install browsers: {e}")
        print_info("Browsers will be installed on first use")


def verify_installation() -> None:
    """Verify that the installation was successful."""
    print_header("Verifying Installation")
    
    # Check config file
    config_dir = get_cursor_config_path()
    config_file = config_dir / "mcp-config.json"
    
    if config_file.exists():
        try:
            with open(config_file, "r") as f:
                config = json.load(f)
            if "mcpServers" in config and "webRenderCraw-mcp" in config["mcpServers"]:
                print_success("Configuration file valid")
            else:
                print_error("Configuration incomplete")
                sys.exit(1)
        except json.JSONDecodeError:
            print_error("Configuration file is corrupted")
            sys.exit(1)
    else:
        print_error("Configuration file not found")
        sys.exit(1)


def print_completion_message() -> None:
    """Print completion message with next steps."""
    print_header("Installation Complete!")
    
    print(f"{Colors.OKGREEN}The webRenderCraw-mcp is now installed and configured.{Colors.ENDC}\n")
    
    print(f"{Colors.BOLD}Next Steps:{Colors.ENDC}")
    print("1. Restart Cursor IDE completely (quit and reopen)")
    print("2. The MCP will be available in the Tools section")
    print("")
    
    print(f"{Colors.BOLD}Available Tools:{Colors.ENDC}")
    print("  • fetch_page  - Fetch a single web page as Markdown")
    print("  • crawl_docs  - Crawl documentation sites via sidebar navigation")
    print("  • crawl_site  - Recursively crawl entire websites")
    print("")
    
    print(f"{Colors.BOLD}Configuration:{Colors.ENDC}")
    print(f"  Location: {get_cursor_config_path() / 'mcp-config.json'}")
    print("")


def main() -> None:
    """Main installation flow."""
    script_dir = Path(__file__).parent.resolve()
    
    print(f"{Colors.BOLD}{Colors.HEADER}")
    print("╔══════════════════════════════════════════════════════════╗")
    print("║        webRenderCraw MCP - Cursor IDE Installation          ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print(f"{Colors.ENDC}")
    
    try:
        check_python()
        check_pip()
        install_package(script_dir)
        install_playwright_browsers()
        configure_cursor()
        verify_installation()
        print_completion_message()
    except KeyboardInterrupt:
        print("\n")
        print_warning("Installation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print("\n")
        print_error(f"Installation failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
