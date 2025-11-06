#!/usr/bin/env python3
"""
MCP Client Test

This script tests the MCP servers by connecting to them and listing their tools.
"""

import json
import sys
import requests
import time
from pathlib import Path

def test_mcp_server(base_url, name):
    """Test an MCP server."""
    print(f"\n===== Testing {name} at {base_url} =====")
    
    endpoints = [
        '/sse',
        '/tools',
        '/',
        '/info',
        '/docs',  # FastAPI Swagger docs
        '/openapi.json'  # OpenAPI spec
    ]
    
    for endpoint in endpoints:
        url = f"{base_url}{endpoint}"
        try:
            print(f"Trying {url}...")
            headers = {'Accept': 'application/json'}
            response = requests.get(url, headers=headers, timeout=2)
            print(f"  Status: {response.status_code}")
            
            if response.status_code == 200:
                try:
                    content_type = response.headers.get('content-type', '')
                    if 'json' in content_type:
                        data = response.json()
                        print(f"  Response: {json.dumps(data, indent=2)[:200]}...")
                    else:
                        print(f"  Content-Type: {content_type}")
                        print(f"  Response length: {len(response.text)} chars")
                except Exception as e:
                    print(f"  Error parsing response: {e}")
        except Exception as e:
            print(f"  Error: {e}")

def main():
    try:
        # Read MCP configuration
        config_path = Path('.cursor/mcp.json')
        if not config_path.exists():
            print("MCP configuration not found at .cursor/mcp.json")
            return
        
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        # Find SSE servers
        servers = {}
        for name, server_config in config.get('mcpServers', {}).items():
            if server_config.get('transport') == 'sse':
                url = server_config.get('url')
                if url:
                    base_url = url.rsplit('/sse', 1)[0]  # Remove /sse from the end
                    servers[name] = base_url
        
        if not servers:
            print("No SSE servers found in configuration")
            return
        
        # Test each server
        print(f"Found {len(servers)} SSE servers in configuration")
        for name, url in servers.items():
            test_mcp_server(url, name)
            time.sleep(1)  # Pause between server tests
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main() 