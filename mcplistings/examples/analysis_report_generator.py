#!/usr/bin/env python
"""
MCP Servers Analysis Report Generator (Accessible, Autonomous Version)

This script generates a comprehensive analysis report of MCP servers, technologies, and tools.
It is designed for fully hands-free, autonomous operation for Da vid (non-verbal, paralyzed dev).
All actions are logged, reversible, and optimized for accessibility and competitive coding.

Code Regions:
- generate_analysis_report: (output_dir:str, server_limit:int=100, enhanced:bool=True) -> str
    Input: output_dir, server_limit, enhanced
    Output: Path to generated report file
- main: () -> int
    Input: None (uses CLI args)
    Output: Exit code (0=success)

Status window, logging, and error handling are integrated for accessibility.
"""

import os
import json
import argparse
import logging
from datetime import datetime
from mcptools import MCP_Scraper, MCP_Analyzer

# Setup logging for accessibility and rollback
LOG_FILE = "analysis_report_generator.log"
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

def log_and_print(msg, level="info"):
    """Log and print a message (screen-reader friendly)."""
    print(msg)
    getattr(logging, level)(msg)

def show_status(state, last_action, mic=False, tts=False, dd_status="awaiting"):
    """Display status window (for accessibility)."""
    status = (
        f"[STATUS] State: {state} | Last: {last_action} | "
        f"Mic: {'on' if mic else 'off'} | TTS: {'on' if tts else 'off'} | DD: {dd_status}"
    )
    print(status)
    logging.info(status)

def generate_analysis_report(output_dir, server_limit=100, enhanced=True):
    """
    Generate a comprehensive analysis report of MCP servers.

    Args:
        output_dir (str): Output directory
        server_limit (int): Limit of servers to scrape
        enhanced (bool): Whether to use enhanced analysis

    Returns:
        str: Path to generated report file
    """
    show_status("PLAN", "Start report generation")
    os.makedirs(output_dir, exist_ok=True)

    # File paths
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    servers_file = os.path.join(output_dir, f"mcp_servers_{timestamp}.json")
    report_file = os.path.join(output_dir, f"analysis_report_{timestamp}.md")

    # Step 1: Scrape new data
    log_and_print(f"1. Scraping MCP servers (limit: {server_limit})...")
    try:
        scraper = MCP_Scraper()
        servers = scraper.get_server_details(limit=server_limit, enhanced=enhanced)
        scraper.save_details_to_file(servers_file)
        log_and_print(f"2. Server data saved to {servers_file}")
    except Exception as e:
        log_and_print(f"❌ error: Failed to scrape servers: {e}", "error")
        show_status("ERROR", "Scrape failed")
        return None

    # Step 2: Analyze the server data
    log_and_print("3. Analyzing server data...")
    try:
        analyzer = MCP_Analyzer(servers)
        stats = analyzer.generate_statistics()
        log_and_print(f"4. Found {stats['total_servers']} servers with {stats['total_tools']} tools")
        tech_trends = analyzer.analyze_technology_trends()
        top_techs = sorted(tech_trends.items(), key=lambda x: x[1], reverse=True)[:10]
        log_and_print("5. Top technologies:")
        for tech, count in top_techs:
            log_and_print(f"   - {tech}: {count}")
    except Exception as e:
        log_and_print(f"❌ error: Analysis failed: {e}", "error")
        show_status("ERROR", "Analysis failed")
        return None

    # Step 3: Generate the report
    log_and_print(f"6. Generating analysis report to {report_file}...")
    try:
        if enhanced:
            report_content = analyzer.generate_enhanced_report()
        else:
            report_content = analyzer.generate_report()
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report_content)
        log_and_print(f"7. Analysis report generated: {report_file}")
        log_and_print(f"8. Report contains {len(report_content.splitlines())} lines of analysis")
    except Exception as e:
        log_and_print(f"❌ error: Report generation failed: {e}", "error")
        show_status("ERROR", "Report generation failed")
        return None

    # Step 4: Print summary insights (screen-reader friendly, numbered)
    log_and_print("\n9. Key Insights:")
    try:
        insights = analyzer.extract_key_insights(count=5)
        for i, insight in enumerate(insights, 1):
            log_and_print(f"{i}. {insight}")
    except Exception as e:
        log_and_print(f"❌ error: Key insights extraction failed: {e}", "error")

    log_and_print("\n10. Recommended Actions:")
    try:
        actions = analyzer.recommend_actions(count=3)
        for i, action in enumerate(actions, 1):
            log_and_print(f"{i}. {action}")
    except Exception as e:
        log_and_print(f"❌ error: Action recommendation failed: {e}", "error")

    log_and_print("\n11. Next Steps:")
    log_and_print("1. Review the detailed analysis report")
    log_and_print("2. Use the MCPTools library to generate optimized tools based on this analysis")
    log_and_print("3. Consider running a focused analysis on specific technology categories")

    show_status("REPORT", "Report generated", mic=True, tts=True, dd_status="awaiting")
    return report_file

def main():
    """
    Main entry point for accessible, autonomous MCP analysis report generation.

    Returns:
        int: Exit code (0=success, 1=error)
    """
    parser = argparse.ArgumentParser(description="Generate an MCP servers analysis report (accessible, autonomous)")
    parser.add_argument("--output-dir", type=str, default="output", help="Output directory")
    parser.add_argument("--server-limit", type=int, default=100, help="Limit of servers to scrape")
    parser.add_argument("--basic", action="store_true", help="Use basic analysis instead of enhanced")
    parser.add_argument("--log", type=str, default=LOG_FILE, help="Log file path")

    args = parser.parse_args()
    global LOG_FILE
    LOG_FILE = args.log

    show_status("INIT", "Parsing arguments")
    report_path = generate_analysis_report(
        args.output_dir,
        args.server_limit,
        not args.basic
    )

    if report_path:
        log_and_print(f"✅ done: Report available at {report_path}")
        show_status("COMPLETE", "Report ready", mic=False, tts=True, dd_status="awaiting")
        return 0
    else:
        log_and_print("❌ error: Report generation failed", "error")
        show_status("FAILED", "Report failed", mic=False, tts=True, dd_status="awaiting")
        return 1

if __name__ == "__main__":
    exit(main())