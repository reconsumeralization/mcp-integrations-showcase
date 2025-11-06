"""
Main module for MCPTools - Command line interface
"""

import argparse
import os
import sys
from .scraper import MCP_Scraper
from .analyzer import MCP_Analyzer
from .toolmaker import MCP_ToolMaker
from .recommender import MCP_Recommender

def main():
    """Main function for the CLI interface"""
    parser = argparse.ArgumentParser(description="MCPTools - Library for MCP server analysis and tool creation")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Scraper command
    scraper_parser = subparsers.add_parser("scrape", help="Scrape MCP servers")
    scraper_parser.add_argument("--limit", type=int, default=0, help="Limit the number of servers to scrape (0 for all)")
    scraper_parser.add_argument("--output", type=str, default="mcp_servers_detailed.json", help="Output JSON file")
    scraper_parser.add_argument("--urls-only", action="store_true", help="Only scrape URLs, not server details")
    scraper_parser.add_argument("--urls-file", type=str, default="mcp_servers.txt", help="Output file for URLs")
    
    # Analyzer command
    analyzer_parser = subparsers.add_parser("analyze", help="Analyze MCP servers data")
    analyzer_parser.add_argument("--input", type=str, required=True, help="Input JSON file with server data")
    analyzer_parser.add_argument("--output", type=str, default="mcp_analysis_report.md", help="Output report file")
    
    # Tool maker command
    toolmaker_parser = subparsers.add_parser("make-tools", help="Create MCP tools for Cursor")
    toolmaker_parser.add_argument("--input", type=str, required=True, help="Input JSON file with server data")
    toolmaker_parser.add_argument("--output", type=str, default="cursor_mcp_tools.json", help="Output tools file")
    toolmaker_parser.add_argument("--count", type=int, default=40, help="Number of tools to create (max)")
    toolmaker_parser.add_argument("--report", type=str, help="Generate a report of the tools (optional)")
    
    # Recommender command
    recommender_parser = subparsers.add_parser("recommend", help="Recommend MCP tools for scenarios")
    recommender_parser.add_argument("--input", type=str, required=True, help="Input JSON file with tool data")
    recommender_parser.add_argument("--scenario", type=str, help="Scenario to generate tools for")
    recommender_parser.add_argument("--output", type=str, help="Output tools file")
    recommender_parser.add_argument("--count", type=int, default=10, help="Number of tools to recommend")
    recommender_parser.add_argument("--list-scenarios", action="store_true", help="List available scenarios")
    recommender_parser.add_argument("--report", type=str, help="Generate a report of all scenarios (optional)")
    
    # Run all in sequence
    full_parser = subparsers.add_parser("full", help="Run scraper, analyzer, and tool maker in sequence")
    full_parser.add_argument("--limit", type=int, default=50, help="Limit the number of servers to scrape")
    full_parser.add_argument("--tool-count", type=int, default=40, help="Number of tools to create")
    full_parser.add_argument("--output-dir", type=str, default="output", help="Output directory")
    
    # Parse arguments
    args = parser.parse_args()
    
    # Run command
    if args.command == "scrape":
        run_scraper(args)
    elif args.command == "analyze":
        run_analyzer(args)
    elif args.command == "make-tools":
        run_toolmaker(args)
    elif args.command == "recommend":
        run_recommender(args)
    elif args.command == "full":
        run_full_pipeline(args)
    else:
        parser.print_help()
        return 1
    
    return 0

def run_scraper(args):
    """Run the scraper"""
    scraper = MCP_Scraper()
    
    if args.urls_only:
        # Just get and save URLs
        scraper.get_server_urls(limit=args.limit)
        scraper.save_urls_to_file(filepath=args.urls_file)
        print(f"URLs saved to {args.urls_file}")
    else:
        # Get and save full server details
        scraper.get_server_details(limit=args.limit)
        scraper.save_details_to_file(filepath=args.output)
        print(f"Server details saved to {args.output}")

def run_analyzer(args):
    """Run the analyzer"""
    analyzer = MCP_Analyzer()
    analyzer.load_data(args.input)
    analyzer.run_all_analyses()
    analyzer.generate_report(args.output)
    print(f"Analysis report generated: {args.output}")

def run_toolmaker(args):
    """Run the tool maker"""
    toolmaker = MCP_ToolMaker()
    toolmaker.load_data(args.input)
    toolmaker.select_top_tools(count=args.count)
    toolmaker.generate_cursor_tools_file(output_filepath=args.output, count=args.count)
    print(f"Cursor tools file generated: {args.output}")
    
    if args.report:
        toolmaker.generate_tools_report(output_filepath=args.report, count=args.count)
        print(f"Tools report generated: {args.report}")

def run_recommender(args):
    """Run the recommender"""
    recommender = MCP_Recommender()
    recommender.load_tools(args.input)
    
    if args.list_scenarios:
        print("Available scenarios:")
        for scenario in sorted(recommender.scenarios.keys()):
            print(f"  - {scenario}")
        return
    
    if args.report:
        recommender.generate_scenario_report(output_filepath=args.report, count=args.count)
        print(f"Scenario report generated: {args.report}")
        return
    
    if args.scenario:
        output_file = args.output
        if not output_file:
            output_file = f"mcp_tools_{args.scenario}.json"
            
        recommender.generate_tools_for_scenario(
            scenario=args.scenario,
            output_filepath=output_file,
            count=args.count
        )
        print(f"Tools for scenario '{args.scenario}' generated: {output_file}")
    else:
        print("Please specify a scenario with --scenario or list available scenarios with --list-scenarios")

def run_full_pipeline(args):
    """Run the full pipeline: scrape, analyze, make tools"""
    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)
    
    # File paths
    servers_file = os.path.join(args.output_dir, "mcp_servers_detailed.json")
    analysis_file = os.path.join(args.output_dir, "mcp_analysis_report.md")
    tools_file = os.path.join(args.output_dir, "cursor_mcp_tools.json")
    tools_report = os.path.join(args.output_dir, "mcp_tools_report.md")
    scenario_report = os.path.join(args.output_dir, "mcp_scenario_report.md")
    
    # Step 1: Scrape
    print("==== Step 1: Scraping MCP servers ====")
    scraper = MCP_Scraper()
    scraper.get_server_details(limit=args.limit)
    scraper.save_details_to_file(filepath=servers_file)
    print(f"Server details saved to {servers_file}")
    
    # Step 2: Analyze
    print("\n==== Step 2: Analyzing server data ====")
    analyzer = MCP_Analyzer()
    analyzer.load_data(servers_file)
    analyzer.run_all_analyses()
    analyzer.generate_report(analysis_file)
    print(f"Analysis report generated: {analysis_file}")
    
    # Step 3: Make tools
    print("\n==== Step 3: Creating Cursor tools ====")
    toolmaker = MCP_ToolMaker()
    toolmaker.load_data(servers_file)
    toolmaker.select_top_tools(count=args.tool_count)
    toolmaker.generate_cursor_tools_file(output_filepath=tools_file, count=args.tool_count)
    toolmaker.generate_tools_report(output_filepath=tools_report, count=args.tool_count)
    print(f"Cursor tools file generated: {tools_file}")
    print(f"Tools report generated: {tools_report}")
    
    # Step 4: Generate scenario recommendations
    print("\n==== Step 4: Generating scenario recommendations ====")
    recommender = MCP_Recommender()
    recommender.load_tools(tools_file)
    recommender.generate_scenario_report(output_filepath=scenario_report)
    print(f"Scenario report generated: {scenario_report}")
    
    print("\n==== Pipeline complete ====")
    print(f"All output files are in: {args.output_dir}")

if __name__ == "__main__":
    sys.exit(main()) 