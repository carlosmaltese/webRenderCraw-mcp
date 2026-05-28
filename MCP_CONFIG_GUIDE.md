# Cursor MCP - webRenderCraw MCP Configuration Guide

This file provides detailed MCP configuration options for `~/.cursor/mcp-config.json`.

## Basic Configuration

```json
{
  "mcpServers": {
    "webRenderCraw-mcp": {
      "command": "webRenderCraw-mcp",
      "type": "stdio"
    }
  }
}
```

## Advanced Configuration

### With Environment Variables

```json
{
  "mcpServers": {
    "webRenderCraw-mcp": {
      "command": "webRenderCraw-mcp",
      "type": "stdio",
      "env": {
        "LOG_LEVEL": "DEBUG",
        "PLAYWRIGHT_TIMEOUT": "120000"
      }
    }
  }
}
```

### Multiple MCPs

```json
{
  "mcpServers": {
    "webRenderCraw-mcp": {
      "command": "webRenderCraw-mcp",
      "type": "stdio"
    },
    "other-mcp": {
      "command": "other-mcp",
      "type": "stdio"
    }
  }
}
```

## Configuration File Location

The configuration file must be located at:

- **macOS/Linux**: `~/.cursor/mcp-config.json`
- **Windows**: `%APPDATA%\Cursor\mcp-config.json`

## MCP Server Types

- **stdio**: Standard input/output (recommended, used by webRenderCraw-mcp)
- **sse**: Server-sent events (alternative, not used here)

## Troubleshooting

If Cursor doesn't recognize the MCP:

1. Verify the JSON is valid: `python3 -m json.tool ~/.cursor/mcp-config.json`
2. Ensure the command is in PATH: `which webRenderCraw-mcp`
3. Check Cursor logs: View → Output → Cursor Agent
4. Restart Cursor completely after changes

## Documentation

- Cursor MCP docs: https://docs.cursor.sh/
- MCP Protocol: https://modelcontextprotocol.io/
