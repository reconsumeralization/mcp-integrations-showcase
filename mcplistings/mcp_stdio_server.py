#!/usr/bin/env python3
"""
MCP Server for MCPTools using stdio transport

This script creates an MCP server with stdio transport that exposes
the MCPTools functionality as tools for use by Cursor.
"""

import os
import json
import logging
from typing import Dict, Any, List

# Import MCP SDK
from mcp.server import Server
from mcp.stdio_server import serve_stdio
from mcp.tools import Tool, Parameter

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
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    filename="mcp_stdio_server.log"  # Log to file instead of stdout for stdio transport
)
logger = logging.getLogger("MCPStdioServer")

def main():
    # Initialize MCP server for stdio
    server = Server()

    # Define tools

    @server.tool("create_sample_data")
    @Parameter("output_path", description="Path where the sample data will be saved", type="string")
    def tool_create_sample_data(output_path: str) -> Dict[str, Any]:
        """Create sample MCP server data."""
        result = create_sample_data(output_path)
        return {"status": "success", "file_path": result}

    @server.tool("clean_data")
    @Parameter("input_path", description="Path to raw data file", type="string")
    @Parameter("output_dir", description="Directory where cleaned data will be saved", type="string")
    def tool_clean_data(input_path: str, output_dir: str) -> Dict[str, Any]:
        """Clean raw MCP server data."""
        result = clean_data(input_path, output_dir)
        return {"status": "success", "file_path": result}

    @server.tool("extract_entities")
    @Parameter("input_path", description="Path to cleaned data file", type="string")
    @Parameter("output_dir", description="Directory where entity data will be saved", type="string")
    def tool_extract_entities(input_path: str, output_dir: str) -> Dict[str, Any]:
        """Extract entities from MCP server data."""
        result = extract_entities(input_path, output_dir)
        return {"status": "success", "file_path": result}

    @server.tool("engineer_features")
    @Parameter("input_path", description="Path to entity data file", type="string")
    @Parameter("output_dir", description="Directory where feature data will be saved", type="string")
    def tool_engineer_features(input_path: str, output_dir: str) -> Dict[str, Any]:
        """Engineer features from MCP server data."""
        result = engineer_features(input_path, output_dir)
        return {"status": "success", "file_path": result}

    @server.tool("generate_report")
    @Parameter("input_path", description="Path to feature data file", type="string")
    @Parameter("output_dir", description="Directory where report will be saved", type="string")
    def tool_generate_report(input_path: str, output_dir: str) -> Dict[str, Any]:
        """Generate a report from MCP server data."""
        result = generate_report(input_path, output_dir)
        return {"status": "success", "file_path": result}

    @server.tool("run_pipeline")
    @Parameter("raw_dir", description="Raw data directory", type="string", default="data/raw")
    @Parameter("processed_dir", description="Processed data directory", type="string", default="data/processed")
    @Parameter("features_dir", description="Features data directory", type="string", default="data/features")
    @Parameter("reports_dir", description="Reports directory", type="string", default="reports")
    @Parameter("sample_file", description="Sample file name", type="string", default="demo_mcp_data.json")
    def tool_run_pipeline(
        raw_dir: str = "data/raw",
        processed_dir: str = "data/processed",
        features_dir: str = "data/features",
        reports_dir: str = "reports",
        sample_file: str = "demo_mcp_data.json"
    ) -> Dict[str, Any]:
        """Run the full MCP analysis pipeline."""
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

    # Start the server using stdio
    logger.info("Starting MCP stdio server")
    serve_stdio(server)

if __name__ == "__main__":
    main() 