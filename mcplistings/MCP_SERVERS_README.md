# MCP Servers for MCPTools

This directory contains MCP (Model Context Protocol) servers that expose the MCPTools functionality to Cursor and other MCP-compatible clients.

## Implementation Note

These servers use FastAPI directly to implement MCP functionality, rather than the MCP Python SDK, due to compatibility issues with the current version of the SDK.

## Setup

First, install the dependencies:

```bash
pip install -r requirements.txt
pip install uvicorn fastapi
```

## Available MCP Servers

### 1. Basic MCP Server

This server exposes the core MCPTools pipeline functions via FastAPI:

**Start the server:**

```bash
python mcp_server.py --host 127.0.0.1 --port 3000
```

### 2. Simple MCP Server

This server provides a minimal example with echo and add tools:

**Start the server:**

```bash
python simple_mcp_server.py
```

## Configuration

The servers are configured in `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "mcptools-sse": {
      "url": "http://127.0.0.1:3000/sse",
      "transport": "sse"
    },
    "simple-mcp": {
      "url": "http://127.0.0.1:3002/sse",
      "transport": "sse"
    }
  }
}
```

## Available Tools

### Core MCPTools Pipeline

From `mcp_server.py`:
- `create_sample_data`: Generate sample MCP server data
- `clean_data`: Clean the raw data
- `extract_entities`: Extract entities from the data
- `engineer_features`: Engineer features for analysis
- `generate_report`: Generate an analysis report
- `run_pipeline`: Run the complete pipeline end-to-end

### Simple MCP Tools

From `simple_mcp_server.py`:
- `echo`: Echo back a message
- `add`: Add two numbers together

## Usage in Cursor

Once the servers are running, Cursor will detect them through the `.cursor/mcp.json` configuration. You can then use the tools in chat by asking Cursor to perform specific tasks using the available tools.

For example:
- "Generate a report on MCP server data"
- "Echo a message back to me"
- "Add two numbers together"

## API Documentation

Each server provides Swagger documentation at the `/docs` endpoint:
- http://127.0.0.1:3000/docs (Main server)
- http://127.0.0.1:3002/docs (Simple server)

## Troubleshooting

If you encounter issues with the MCP servers:

1. Check the console output for error messages
2. Verify the server is running on the correct host and port
3. Make sure the `.cursor/mcp.json` configuration is correct
4. Check that Cursor has the latest version with MCP support 