"""
MCPTools Basic Example

This script demonstrates the basic usage of MCPTools for scraping MCP servers and analyzing them.
"""

import os
import json
from mcptools import MCPScraper, MCPAnalyzer, ToolRecommender

def main():
    """Main function to demonstrate MCPTools functionality"""
    
    print("MCPTools Example Script")
    print("======================\n")
    
    # 1. Scraping: Get MCP server URLs (limited to 5 for demo)
    print("1. Scraping MCP server URLs...")
    scraper = MCPScraper(verbose=True)
    urls = scraper.get_server_urls(limit=5)
    
    # Convert urls from set to list if needed
    if isinstance(urls, set):
        urls = list(urls)
    
    print(f"\nFound {len(urls)} server URLs:")
    for url in urls:
        print(f"  - {url}")
    
    # 2. Extract details from a server (optional, as it requires network access)
    if urls:
        print("\n2. Extracting details from the first server...")
        try:
            server_details = scraper.extract_server_details(urls[0])
            print(f"\nServer details for {urls[0]}:")
            print(f"  - Name: {server_details.get('name', 'N/A')}")
            print(f"  - Description: {server_details.get('description', 'N/A')[:100]}...")
            print(f"  - Author: {server_details.get('author', 'N/A')}")
            print(f"  - Tags: {', '.join(server_details.get('tags', []))}")
            
            # Save details to a file manually (for illustration)
            example_file = "example_server.json"
            with open(example_file, 'w') as f:
                json.dump({urls[0]: server_details}, f, indent=2)
            print(f"\nSaved server details to {example_file}")
            
            # 3. Basic analysis
            print("\n3. Basic analysis of the server...")
            # Analyzer expects a list of servers, not a dict
            analyzer = MCPAnalyzer([server_details])
            
            # Extract technologies
            print("Extracting technologies...")
            technologies = analyzer.extract_technologies()
            if technologies:
                print("\nTechnologies mentioned:")
                for tech, count in technologies[:5]:
                    print(f"  - {tech}: {count}")
            else:
                print("No technologies found in the server details.")
            
            # 4. Tool recommendation
            print("\n4. Tool recommendation example...")
            if os.path.exists("mcp_servers_detailed.json"):
                try:
                    recommender = ToolRecommender(server_file="mcp_servers_detailed.json")
                    web_dev_tools = recommender.recommend_tools("web_development", max_tools=3)
                    
                    print("\nRecommended tools for web development:")
                    for tool in web_dev_tools:
                        print(f"  - {tool.get('name', 'N/A')}: {tool.get('description', 'N/A')[:100]}...")
                except Exception as e:
                    print(f"Tool recommendation error: {e}")
                    print("This feature requires the mcp_servers_detailed.json file.")
            else:
                print("mcp_servers_detailed.json not found. Skipping tool recommendation.")
        
        except Exception as e:
            print(f"\nError: {e}")
            print("Note: Some features require active internet connection and access to pulsemcp.com")
    
    print("\nExample completed!")

if __name__ == "__main__":
    main() 