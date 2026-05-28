#!/usr/bin/env python3
"""
webRenderCraw MCP - Quick Start Script

This script provides a simple way to test the MCP without installing globally.
"""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from webrendercraw_mcp.server import mcp


async def main():
    """Run the MCP server."""
    print("Starting webRenderCraw MCP Server...")
    print("Press Ctrl+C to stop")
    print("")
    print("Available tools:")
    print("  - fetch_page(url: str)")
    print("  - crawl_docs(url: str, max_pages: int)")
    print("  - crawl_site(url: str, max_pages: int)")
    print("")
    
    try:
        mcp.run()
    except KeyboardInterrupt:
        print("\nShutdown requested")
        sys.exit(0)


if __name__ == "__main__":
    asyncio.run(main())
