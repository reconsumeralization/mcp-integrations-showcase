#!/usr/bin/env python
"""
Quick start example for MCPTools
"""

import os
import sys
from mcptools import MCP_Scraper, MCP_Analyzer, MCP_ToolMaker, MCP_Recommender

def main():
    # Create output directory
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)
    
    # File paths
    servers_file = os.path.join(output_dir, "mcp_servers.json")
    analysis_file = os.path.join(output_dir, "analysis_report.md")
    tools_file = os.path.join(output_dir, "cursor_tools.json")
    web_tools_file = os.path.join(output_dir, "web_tools.json")
    
    # Step 1: Scrape MCP servers (limit to 20 for quick demo)
    print("==== Scraping MCP servers ====")
    scraper = MCP_Scraper()
    servers = scraper.get_server_details(limit=20)
    scraper.save_details_to_file(servers_file)
    print(f"Server details saved to {servers_file}")
    
    # Step 2: Analyze server data
    print("\n==== Analyzing server data ====")
    analyzer = MCP_Analyzer(servers)
    results = analyzer.run_all_analyses()
    analyzer.generate_report(analysis_file)
    print(f"Analysis report generated: {analysis_file}")
    
    # Display some insights
    print("\nServer categories:")
    for category, count in results['category_data'][:5]:
        print(f"  - {category}: {count}")
    
    print("\nTop technologies:")
    for tech, count in results['tech_data'][:5]:
        print(f"  - {tech}: {count}")
    
    # Step 3: Create tools for Cursor
    print("\n==== Creating Cursor tools ====")
    toolmaker = MCP_ToolMaker(servers)
    tools = toolmaker.select_top_tools(count=40)
    toolmaker.generate_cursor_tools_file(tools_file)
    print(f"Cursor tools file generated: {tools_file}")
    
    # Step 4: Recommend tools for web development
    print("\n==== Recommending tools for web development ====")
    recommender = MCP_Recommender(tools)
    web_tools = recommender.recommend_tools_for_scenario("web_development")
    recommender.generate_tools_for_scenario("web_development", web_tools_file)
    print(f"Web development tools generated: {web_tools_file}")
    
    # Show sample tools
    if web_tools:
        print("\nSample web development tools:")
        for i, tool in enumerate(web_tools[:3], 1):
            print(f"  {i}. {tool.get('name')}: {tool.get('description')[:50]}...")
    
    print("\n==== Quick start complete ====")
    print(f"All output files are in: {output_dir}")

if __name__ == "__main__":
    main() 