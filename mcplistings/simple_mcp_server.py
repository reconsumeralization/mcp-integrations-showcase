#!/usr/bin/env python3
"""
Simple MCP Server Example for Cursor Integration

This is a minimal example of an MCP server using FastAPI directly.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import uvicorn
import json
import logging
from typing import Dict, Any, List, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("SimpleMCPServer")

# Create FastAPI app
app = FastAPI(title="Simple MCP Server")

# Define tools
tools = [
    {
        "name": "echo",
        "description": "Echo the provided message back to the client",
        "parameters": [
            {
                "name": "message",
                "description": "Message to echo back",
                "type": "string",
                "required": True
            }
        ]
    },
    {
        "name": "add",
        "description": "Add two numbers together",
        "parameters": [
            {
                "name": "a",
                "description": "First number",
                "type": "number",
                "required": True
            },
            {
                "name": "b",
                "description": "Second number",
                "type": "number",
                "required": True
            }
        ]
    }
]

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Simple MCP Server"}

@app.get("/info")
async def info():
    """Server info endpoint"""
    return {
        "name": "Simple MCP Server",
        "version": "1.0.0",
        "mcp_version": "2025-03-26"
    }

@app.get("/tools")
async def get_tools():
    """List available tools"""
    return {"tools": tools}

@app.post("/tools/{tool_name}")
async def call_tool(tool_name: str, request: Request):
    """Call a specific tool"""
    try:
        # Parse request body
        body = await request.json()
        params = body.get("params", {})
        
        if tool_name == "echo":
            if "message" not in params:
                return JSONResponse(
                    status_code=400,
                    content={"error": "Missing required parameter: message"}
                )
            return {"message": params["message"]}
        
        elif tool_name == "add":
            if "a" not in params or "b" not in params:
                return JSONResponse(
                    status_code=400,
                    content={"error": "Missing required parameters: a and/or b"}
                )
            try:
                a = float(params["a"])
                b = float(params["b"])
                return {"result": a + b}
            except (ValueError, TypeError):
                return JSONResponse(
                    status_code=400,
                    content={"error": "Parameters a and b must be numbers"}
                )
        
        else:
            return JSONResponse(
                status_code=404,
                content={"error": f"Tool not found: {tool_name}"}
            )
    
    except Exception as e:
        logger.error(f"Error calling tool: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

@app.get("/sse")
async def sse():
    """SSE endpoint (placeholder)"""
    return {"message": "SSE transport endpoint"}

if __name__ == "__main__":
    logger.info("Starting Simple MCP server on http://127.0.0.1:3002")
    uvicorn.run(app, host="127.0.0.1", port=3002) 