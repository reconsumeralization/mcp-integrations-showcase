# MCPTools Installation and Usage Guide

This guide provides step-by-step instructions for installing and using the MCPTools package, a library for scraping, analyzing, and creating MCP (Model Context Protocol) tools for Cursor.

## Prerequisites

- Python 3.7 or higher
- pip (Python package installer)
- Internet connection (for scraping and accessing MCP servers)

## Installation

### Step 1: Set up a virtual environment (recommended)

```bash
# Create a virtual environment
python -m venv mcpenv

# Activate the virtual environment
# On Windows:
mcpenv\Scripts\activate
# On macOS/Linux:
source mcpenv/bin/activate
```

### Step 2: Install dependencies

```bash
# Install required packages
pip install -r requirements.txt
```

### Step 3: Install MCPTools in development mode

```bash
# Install the package
pip install -e .
```

## Usage Examples

### Basic Usage

```python
# Import the main classes
from mcptools import MCPScraper, MCPAnalyzer, ToolRecommender

# Initialize a scraper
scraper = MCPScraper(verbose=True)

# Get server URLs (with optional limit)
urls = scraper.get_server_urls(limit=10)
print(f"Found {len(urls)} server URLs")

# Extract details from a server
server_details = scraper.extract_server_details(list(urls)[0])
print(f"Server name: {server_details.get('name')}")
```

### Analyzing Server Data

```python
# Initialize an analyzer with server data
analyzer = MCPAnalyzer([server_details])

# Extract mentioned technologies
technologies = analyzer.extract_technologies()
print("Technologies mentioned:")
for tech, count in technologies[:5]:
    print(f"- {tech}: {count}")

# Analyze tags
tags = analyzer.analyze_tags()
print("Popular tags:")
for tag, count in tags:
    print(f"- {tag}: {count}")
```

### Using the Tool Recommender

```python
# Load a detailed server file
recommender = ToolRecommender(server_file="mcp_servers_detailed.json")

# Get recommendations for a specific scenario
web_dev_tools = recommender.recommend_tools("web_development", max_tools=5)
print("Recommended tools for web development:")
for tool in web_dev_tools:
    print(f"- {tool.get('name')}: {tool.get('description')}")
```

## Example Scripts

The package includes an example script (`example.py`) that demonstrates basic usage:

```bash
# Run the example script
python example.py
```

## Command Line Interface

MCPTools can be used from the command line:

```bash
# Scrape MCP servers
mcptools scrape --limit 50

# Analyze server data
mcptools analyze --input mcp_servers_detailed.json

# Create a set of 40 tools for Cursor
mcptools make-tools --input mcp_servers_detailed.json --output cursor_mcp_tools.json

# Recommend tools for a specific scenario
mcptools recommend --input cursor_mcp_tools.json --scenario web_development
```

## Troubleshooting

### Common Issues

1. **Import errors**: Make sure the package is installed correctly with `pip install -e .`
2. **Network errors**: Check your internet connection and access to pulsemcp.com
3. **Missing dependencies**: Ensure all requirements are installed with `pip install -r requirements.txt`

### Getting Help

For more information, refer to:

- The project README.md file
- Documentation in the code docstrings
- The example scripts in the package

## Uninstallation

To uninstall MCPTools:

```bash
# Deactivate the virtual environment (if using one)
deactivate

# Remove the package
pip uninstall mcptools
```
