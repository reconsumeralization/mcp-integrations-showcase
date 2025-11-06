#!/usr/bin/env python
"""
Cursor Tools Generator Example

This example demonstrates how to use MCPTools to generate an optimized
set of tools for Cursor based on specific development scenarios.
"""

import os
import sys
import json
import argparse
from mcptools import MCP_Scraper, MCP_Analyzer, MCP_ToolMaker, MCP_Recommender

def generate_tools_for_scenario(scenario, output_dir, server_limit=50, tool_limit=40):
    """
    Generate tools for a specific scenario
    
    Args:
        scenario (str): Development scenario (e.g., 'web_development')
        output_dir (str): Output directory
        server_limit (int): Limit of servers to scrape
        tool_limit (int): Limit of tools to generate
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # File paths
    servers_file = os.path.join(output_dir, "mcp_servers.json")
    tools_file = os.path.join(output_dir, f"cursor_tools_{scenario}.json")
    
    # Step 1: Check if we already have the server data
    if os.path.exists(servers_file):
        print(f"Using existing server data from {servers_file}")
        with open(servers_file, 'r', encoding='utf-8') as f:
            servers = json.load(f)
    else:
        # Scrape server data
        print(f"Scraping MCP servers (limit: {server_limit})...")
        scraper = MCP_Scraper()
        servers = scraper.get_server_details(limit=server_limit)
        scraper.save_details_to_file(servers_file)
        print(f"Server data saved to {servers_file}")
    
    # Step 2: Generate all tools
    print("Extracting and optimizing tools...")
    toolmaker = MCP_ToolMaker(servers)
    all_tools = toolmaker.select_top_tools(count=tool_limit)
    
    # Step 3: Recommend tools for scenario
    print(f"Recommending tools for {scenario}...")
    recommender = MCP_Recommender(all_tools)
    
    # Check if it's a predefined scenario or custom query
    if scenario in recommender.scenarios:
        scenario_tools = recommender.recommend_tools_for_scenario(scenario, count=tool_limit)
        print(f"Found {len(scenario_tools)} tools for scenario: {scenario}")
    else:
        scenario_tools = recommender.recommend_tools_for_query(scenario, count=tool_limit)
        print(f"Found {len(scenario_tools)} tools matching query: {scenario}")
    
    # Generate tools file
    tools_file_content = recommender.generate_tools_for_scenario(
        scenario=scenario,
        output_filepath=tools_file,
        count=tool_limit
    )
    
    print(f"\nGenerated Cursor tools file: {tools_file}")
    print(f"Contains {len(tools_file_content['tools'])} tools for {scenario}")
    
    # Print sample tools
    if tools_file_content['tools']:
        print("\nSample tools:")
        for i, tool in enumerate(tools_file_content['tools'][:5], 1):
            name = tool.get('name', '')
            desc = tool.get('description', '')
            print(f"{i}. {name}")
            print(f"   {desc[:100]}..." if len(desc) > 100 else f"   {desc}")
    
    print("\nUsage:")
    print(f"1. Copy {tools_file} to your Cursor configuration directory")
    print("2. Configure Cursor to use these tools")
    print("3. Enjoy your scenario-optimized tools!")

def main():
    parser = argparse.ArgumentParser(description="Generate Cursor tools for specific scenarios")
    parser.add_argument("scenario", type=str, help="Development scenario or search query")
    parser.add_argument("--output-dir", type=str, default="output", help="Output directory")
    parser.add_argument("--server-limit", type=int, default=50, help="Limit of servers to scrape")
    parser.add_argument("--tool-limit", type=int, default=40, help="Limit of tools to generate")
    parser.add_argument("--list-scenarios", action="store_true", help="List available predefined scenarios")
    
    args = parser.parse_args()
    
    # If the user requested to list scenarios
    if args.list_scenarios:
        recommender = MCP_Recommender()
        print("Available predefined scenarios:")
        for scenario in sorted(recommender.scenarios.keys()):
            scenario_name = scenario.replace('_', ' ').title()
            keywords = recommender.scenarios[scenario][:5]
            print(f"  - {scenario_name}")
            print(f"    Keywords: {', '.join(keywords)}...")
        return
    
    # Generate tools for the specified scenario
    generate_tools_for_scenario(
        args.scenario,
        args.output_dir,
        args.server_limit,
        args.tool_limit
    )

if __name__ == "__main__":
    main() 