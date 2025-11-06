#!/usr/bin/env python3
"""
MCPTools Enhanced Server

This server provides additional tools that showcase other MCP capabilities
beyond the basic MCPTools functionality.
"""

import os
import json
import logging
import argparse
import sys
import subprocess
import uvicorn
from pathlib import Path
from typing import Dict, Any, List, Optional
import base64
from datetime import datetime

# Import MCP SDK
from mcp.server import Server
from mcp.server.fastmcp import FastMCP
from mcp.tools import Tool, Parameter

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("MCPEnhancedServer")

def create_app():
    # Initialize MCP server with FastMCP
    server = Server()
    app = FastMCP(server=server)

    # Define additional tools beyond the basic MCPTools pipeline

    @server.tool("list_directory")
    @Parameter("directory", description="Directory path to list", type="string", default=".")
    def tool_list_directory(directory: str = ".") -> Dict[str, Any]:
        """List files and directories at the specified path."""
        try:
            path = Path(directory)
            if not path.exists():
                return {"status": "error", "message": f"Directory '{directory}' does not exist"}
            
            if not path.is_dir():
                return {"status": "error", "message": f"'{directory}' is not a directory"}
            
            files = []
            directories = []
            
            for item in path.iterdir():
                if item.is_file():
                    files.append({
                        "name": item.name,
                        "size": item.stat().st_size,
                        "modified": datetime.fromtimestamp(item.stat().st_mtime).isoformat()
                    })
                elif item.is_dir():
                    directories.append({
                        "name": item.name,
                        "modified": datetime.fromtimestamp(item.stat().st_mtime).isoformat()
                    })
            
            return {
                "status": "success",
                "path": str(path.absolute()),
                "directories": directories,
                "files": files
            }
        except Exception as e:
            logger.error(f"Error listing directory: {e}")
            return {"status": "error", "message": str(e)}

    @server.tool("read_file")
    @Parameter("file_path", description="Path to the file to read", type="string")
    @Parameter("max_lines", description="Maximum number of lines to read", type="integer", default=100)
    def tool_read_file(file_path: str, max_lines: int = 100) -> Dict[str, Any]:
        """Read the contents of a file."""
        try:
            path = Path(file_path)
            if not path.exists():
                return {"status": "error", "message": f"File '{file_path}' does not exist"}
            
            if not path.is_file():
                return {"status": "error", "message": f"'{file_path}' is not a file"}
            
            content = []
            with open(path, 'r', encoding='utf-8') as f:
                for i, line in enumerate(f):
                    if i >= max_lines:
                        break
                    content.append(line.rstrip('\n'))
            
            return {
                "status": "success",
                "path": str(path.absolute()),
                "content": content,
                "lines_read": len(content),
                "truncated": len(content) >= max_lines
            }
        except Exception as e:
            logger.error(f"Error reading file: {e}")
            return {"status": "error", "message": str(e)}

    @server.tool("write_file")
    @Parameter("file_path", description="Path to the file to write", type="string")
    @Parameter("content", description="Content to write to the file", type="string")
    @Parameter("append", description="Append to the file instead of overwriting", type="boolean", default=False)
    def tool_write_file(file_path: str, content: str, append: bool = False) -> Dict[str, Any]:
        """Write content to a file."""
        try:
            path = Path(file_path)
            
            # Create parent directories if they don't exist
            if not path.parent.exists():
                path.parent.mkdir(parents=True, exist_ok=True)
            
            mode = 'a' if append else 'w'
            with open(path, mode, encoding='utf-8') as f:
                f.write(content)
            
            return {
                "status": "success",
                "path": str(path.absolute()),
                "operation": "append" if append else "write",
                "bytes_written": len(content.encode('utf-8'))
            }
        except Exception as e:
            logger.error(f"Error writing file: {e}")
            return {"status": "error", "message": str(e)}

    @server.tool("run_command")
    @Parameter("command", description="Command to run", type="string")
    @Parameter("working_dir", description="Working directory", type="string", default=None)
    def tool_run_command(command: str, working_dir: Optional[str] = None) -> Dict[str, Any]:
        """Run a shell command and return the output."""
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=working_dir,
                capture_output=True,
                text=True
            )
            
            return {
                "status": "success",
                "command": command,
                "exit_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr
            }
        except Exception as e:
            logger.error(f"Error running command: {e}")
            return {"status": "error", "message": str(e)}

    @server.tool("analyze_mcp_config")
    @Parameter("config_file", description="Path to MCP config file", type="string", default=".cursor/mcp.json")
    def tool_analyze_mcp_config(config_file: str = ".cursor/mcp.json") -> Dict[str, Any]:
        """Analyze an MCP configuration file."""
        try:
            path = Path(config_file)
            if not path.exists():
                return {"status": "error", "message": f"Config file '{config_file}' does not exist"}
            
            with open(path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            servers = {}
            total_servers = 0
            transports = {"stdio": 0, "sse": 0, "other": 0}
            
            if "mcpServers" in config:
                for server_name, server_config in config["mcpServers"].items():
                    total_servers += 1
                    
                    server_info = {
                        "name": server_name,
                        "transport": server_config.get("transport", "unknown")
                    }
                    
                    if server_info["transport"] == "stdio":
                        transports["stdio"] += 1
                        server_info["command"] = server_config.get("command")
                        server_info["args"] = server_config.get("args", [])
                    elif server_info["transport"] == "sse":
                        transports["sse"] += 1
                        server_info["url"] = server_config.get("url")
                    else:
                        transports["other"] += 1
                    
                    servers[server_name] = server_info
            
            return {
                "status": "success",
                "path": str(path.absolute()),
                "servers": servers,
                "total_servers": total_servers,
                "transport_summary": transports
            }
        except Exception as e:
            logger.error(f"Error analyzing MCP config: {e}")
            return {"status": "error", "message": str(e)}

    return app

def main():
    parser = argparse.ArgumentParser(description="Enhanced MCP Server")
    parser.add_argument("--host", default="127.0.0.1", help="Server host")
    parser.add_argument("--port", type=int, default=3001, help="Server port")
    args = parser.parse_args()

    # Create FastMCP application
    app = create_app()

    # Start the server
    logger.info(f"Starting Enhanced MCP server at {args.host}:{args.port}")
    uvicorn.run(app, host=args.host, port=args.port)

if __name__ == "__main__":
    main() 