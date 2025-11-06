#!/usr/bin/env python3
"""
MCP Server for MCPTools

This script creates an MCP server using FastAPI directly that exposes
the MCPTools functionality as tools for use by Cursor.
"""

import os
import json
import logging
import argparse
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

# Import our MCPTools functionality
from mcptools.market_intel.quick_demo import (
    create_sample_data,
    clean_data,
    extract_entities,
    engineer_features,
    generate_report
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("MCPServer")

# Define tools with their parameters
tools = [
    {
        "name": "create_sample_data",
        "description": "Create sample MCP server data",
        "parameters": [
            {
                "name": "output_path",
                "description": "Path where the sample data will be saved",
                "type": "string",
                "required": True
            }
        ]
    },
    {
        "name": "clean_data",
        "description": "Clean raw MCP server data",
        "parameters": [
            {
                "name": "input_path",
                "description": "Path to raw data file",
                "type": "string",
                "required": True
            },
            {
                "name": "output_dir",
                "description": "Directory where cleaned data will be saved",
                "type": "string",
                "required": True
            }
        ]
    },
    {
        "name": "extract_entities",
        "description": "Extract entities from MCP server data",
        "parameters": [
            {
                "name": "input_path",
                "description": "Path to cleaned data file",
                "type": "string",
                "required": True
            },
            {
                "name": "output_dir",
                "description": "Directory where entity data will be saved",
                "type": "string",
                "required": True
            }
        ]
    },
    {
        "name": "engineer_features",
        "description": "Engineer features from MCP server data",
        "parameters": [
            {
                "name": "input_path",
                "description": "Path to entity data file",
                "type": "string",
                "required": True
            },
            {
                "name": "output_dir",
                "description": "Directory where feature data will be saved",
                "type": "string",
                "required": True
            }
        ]
    },
    {
        "name": "generate_report",
        "description": "Generate a report from MCP server data",
        "parameters": [
            {
                "name": "input_path",
                "description": "Path to feature data file",
                "type": "string",
                "required": True
            },
            {
                "name": "output_dir",
                "description": "Directory where report will be saved",
                "type": "string",
                "required": True
            }
        ]
    },
    {
        "name": "run_pipeline",
        "description": "Run the full MCP analysis pipeline",
        "parameters": [
            {
                "name": "raw_dir",
                "description": "Raw data directory",
                "type": "string",
                "required": False,
                "default": "data/raw"
            },
            {
                "name": "processed_dir",
                "description": "Processed data directory",
                "type": "string",
                "required": False,
                "default": "data/processed"
            },
            {
                "name": "features_dir",
                "description": "Features data directory",
                "type": "string",
                "required": False,
                "default": "data/features"
            },
            {
                "name": "reports_dir",
                "description": "Reports directory",
                "type": "string",
                "required": False,
                "default": "reports"
            },
            {
                "name": "sample_file",
                "description": "Sample file name",
                "type": "string",
                "required": False,
                "default": "demo_mcp_data.json"
            }
        ]
    }
]

def create_app():
    # Create FastAPI app
    app = FastAPI(title="MCPTools Server")
    
    @app.get("/")
    async def root():
        """Root endpoint"""
        return {"message": "MCPTools MCP Server"}
    
    @app.get("/info")
    async def info():
        """Server info endpoint"""
        return {
            "name": "MCPTools Server",
            "version": "1.0.0",
            "mcp_version": "2025-03-26",
            "description": "MCP server for MCPTools pipeline functionality"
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
            
            if tool_name == "create_sample_data":
                if "output_path" not in params:
                    return JSONResponse(
                        status_code=400,
                        content={"error": "Missing required parameter: output_path"}
                    )
                
                result = create_sample_data(params["output_path"])
                return {"status": "success", "file_path": result}
            
            elif tool_name == "clean_data":
                if "input_path" not in params or "output_dir" not in params:
                    return JSONResponse(
                        status_code=400,
                        content={"error": "Missing required parameters: input_path and/or output_dir"}
                    )
                
                result = clean_data(params["input_path"], params["output_dir"])
                return {"status": "success", "file_path": result}
            
            elif tool_name == "extract_entities":
                if "input_path" not in params or "output_dir" not in params:
                    return JSONResponse(
                        status_code=400,
                        content={"error": "Missing required parameters: input_path and/or output_dir"}
                    )
                
                result = extract_entities(params["input_path"], params["output_dir"])
                return {"status": "success", "file_path": result}
            
            elif tool_name == "engineer_features":
                if "input_path" not in params or "output_dir" not in params:
                    return JSONResponse(
                        status_code=400,
                        content={"error": "Missing required parameters: input_path and/or output_dir"}
                    )
                
                result = engineer_features(params["input_path"], params["output_dir"])
                return {"status": "success", "file_path": result}
            
            elif tool_name == "generate_report":
                if "input_path" not in params or "output_dir" not in params:
                    return JSONResponse(
                        status_code=400,
                        content={"error": "Missing required parameters: input_path and/or output_dir"}
                    )
                
                result = generate_report(params["input_path"], params["output_dir"])
                return {"status": "success", "file_path": result}
            
            elif tool_name == "run_pipeline":
                # Use default values if parameters are not provided
                raw_dir = params.get("raw_dir", "data/raw")
                processed_dir = params.get("processed_dir", "data/processed")
                features_dir = params.get("features_dir", "data/features")
                reports_dir = params.get("reports_dir", "reports")
                sample_file = params.get("sample_file", "demo_mcp_data.json")
                
                # Ensure directories exist
                for directory in [raw_dir, processed_dir, features_dir, reports_dir]:
                    os.makedirs(directory, exist_ok=True)
                
                # Run pipeline steps
                sample_path = os.path.join(raw_dir, sample_file)
                create_sample_data(sample_path)
                cleaned_path = clean_data(sample_path, processed_dir)
                entity_path = extract_entities(cleaned_path, processed_dir)
                features_path = engineer_features(entity_path, features_dir)
                report_path = generate_report(features_path, reports_dir)
                
                return {
                    "status": "success",
                    "steps": {
                        "create_sample": sample_path,
                        "clean_data": cleaned_path,
                        "extract_entities": entity_path,
                        "engineer_features": features_path,
                        "generate_report": report_path
                    }
                }
            else:
                return JSONResponse(
                    status_code=404,
                    content={"error": f"Tool not found: {tool_name}"}
                )
        
        except Exception as e:
            logger.error(f"Error calling tool {tool_name}: {e}")
            return JSONResponse(
                status_code=500,
                content={"error": str(e)}
            )
    
    @app.get("/sse")
    async def sse():
        """SSE endpoint (placeholder)"""
        return {"message": "SSE transport endpoint"}
    
    return app

def main():
    parser = argparse.ArgumentParser(description="MCP Server for MCPTools")
    parser.add_argument("--host", default="127.0.0.1", help="Server host")
    parser.add_argument("--port", type=int, default=3000, help="Server port")
    args = parser.parse_args()
    
    # Create the app
    app = create_app()
    
    # Start the server
    logger.info(f"Starting MCP server at {args.host}:{args.port}")
    uvicorn.run(app, host=args.host, port=args.port)

if __name__ == "__main__":
    main() 