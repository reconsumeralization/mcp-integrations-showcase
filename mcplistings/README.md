# MCPTools

Accessible, hands-free Python toolkit for scraping, analyzing, and generating MCP tools for Cursor AI editors.

---

## 📋 Overview

MCPTools provides:

- Scraping: Harvest MCP server listings and metadata from pulsemcp.com  
- Analysis: Collate insights, trends, and statistics in Markdown reports  
- Tool Creation: Build and format top-N tool sets for Cursor  
- Recommendation: Suggest scenario-specific tool bundles  

All commands and scripts support voice/blink/terminal operation—no mouse required.

---

## ⚙️ Installation

```bash
# Clone repo
git clone https://github.com/yourusername/mcptools.git
cd mcptools

# Install in editable mode
pip install -e .
```

---

## 💻 CLI Usage

### 1. Scrape MCP Servers

```bash
# Full scrape
mcptools scrape

# Limit number of servers
mcptools scrape --limit 50

# Only fetch URLs
mcptools scrape --urls-only
```

### 2. Analyze Server Data

```bash
mcptools analyze --input mcp_servers_detailed.json
```

### 3. Create Cursor Tools

```bash
# Generate 40 top tools
mcptools make-tools --input mcp_servers_detailed.json \
                   --output cursor_mcp_tools.json

# Also produce a Markdown report
mcptools make-tools --input mcp_servers_detailed.json \
                   --report tools_report.md
```

### 4. Recommend Tools

```bash
# List predefined scenarios
mcptools recommend --input cursor_mcp_tools.json --list-scenarios

# Recommend for one scenario
mcptools recommend --input cursor_mcp_tools.json \
                   --scenario web_development

# Full scenario report
mcptools recommend --input cursor_mcp_tools.json \
                   --scenario data_science \
                   --report scenario_report.md
```

### 5. Full Pipeline

```bash
mcptools full --limit 50 --output-dir output
```

---

## 🐍 Python API

```python
from mcptools import (
    MCP_Scraper,
    MCP_Analyzer,
    MCP_ToolMaker,
    MCP_Recommender
)

# 1. Scrape
scraper = MCP_Scraper()
servers = scraper.get_server_details(limit=50)
scraper.save_details_to_file("mcp_servers.json")

# 2. Analyze
analyzer = MCP_Analyzer(servers)
analyzer.run_all_analyses()
analyzer.generate_report("analysis_report.md")

# 3. Create Tools
toolmaker = MCP_ToolMaker(servers)
tools = toolmaker.select_top_tools(count=40)
toolmaker.generate_cursor_tools_file("cursor_tools.json")

# 4. Recommend
recommender = MCP_Recommender(tools)
web_tools = recommender.recommend_tools_for_scenario("web_development")
recommender.generate_tools_for_scenario("web_development", "web_tools.json")
```

---

## 🔧 Features

### MCP_Scraper

- Multi-threaded crawl of pulsemcp.com listings  
- Detailed metadata extraction  
- Configurable server‐limit and URL‐only modes  
- JSON output  

### MCP_Analyzer

- Pattern detection in names, authors, IDs  
- Category and technology breakdowns  
- Markdown report generation  
- Trend and statistics modules  

### MCP_ToolMaker

- Tool extraction and deduplication  
- Top-N ranking by usefulness and quality  
- Cursor-compatible JSON output  
- Optional Markdown reports  

### MCP_Recommender

- Scenario‐based and free‐text recommendations  
- Predefined scenarios (web, data science, etc.)  
- Full report generation per scenario  

---

## 🚀 Quick Start

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Run the example scripts in `examples/`:
   - `analysis_report_generator.py`
   - `cursor_tools_generator.py`
   - `quick_start.py`

---

## 🕸️ Example Scrapers

## Basic Scraper (`mcp_scraper.py`)

- Purpose: Collect all server listing URLs  
- Run:

  ```bash
  python mcp_scraper.py
  ```

- Output: `mcp_servers.txt` (one URL per line)

### Enhanced Scraper (`mcp_enhanced_scraper.py`)

- Purpose: Fetch full metadata for each server  
- Run:

  ```bash
  python mcp_enhanced_scraper.py
  ```

- Output: `mcp_servers_detailed.json`  
- Features: multi-threaded, polite rate limits, missing-field safety

---

## 📊 Data Analysis

## Analyzer Script (`mcp_analyzer.py`)

- Purpose: Generate stats and insights  
- Run:

  ```bash
  python mcp_analyzer.py
  ```

- Outputs:
  - `mcp_analysis_report.md` (Markdown with tables and charts)
  - Optional visualizations (charts)

---

## 📁 Outputs

- `mcp_servers.txt` — Raw server URLs  
- `mcp_servers_detailed.json` — Full metadata array  
- `analysis_report.md` / `mcp_analysis_report.md` — Insights report  
- `cursor_tools.json` — Cursor-formatted tool list  
- `tools_report.md` — Tool selection summary  
- `scenario_report.md` — Recommended tools per scenario  

---

## ♿ Accessibility & Automation

- Voice/blink/terminal first—no GUI or manual steps  
- Detailed action logs for auditing and rollback  
- Modular code for easy extension in headless environments  

---

## 🛠️ Troubleshooting & Tips

- **Rate‐limit errors**: Wait and retry; adjust crawl delay  
- **Missing data**: Use enhanced mode (`--urls-only=False`)  
- **Large-scale runs**: Increase threads or split by category  
- Extend or automate each module via Python API as needed  

---

## 🤝 Contributing & License

- Contributions welcome via Pull Requests  
- Licensed under MIT — see `LICENSE` for full text  

## 🛠️ Data Pipeline CLI

After installing mcptools, you can use the `mcptools-pipeline` entry point to run individual stages of the data pipeline:

```bash
# Generate sample data
mcptools-pipeline create-sample --output data/raw/demo_mcp_data.json

# Clean data
mcptools-pipeline clean-data --input data/raw/demo_mcp_data.json --output-dir data/processed

# Extract entities
mcptools-pipeline extract-entities --input data/processed/cleaned_demo_mcp_data.json --output-dir data/processed

# Engineer features
mcptools-pipeline engineer-features --input data/processed/entities_cleaned_demo_mcp_data.json --output-dir data/features

# Generate report
mcptools-pipeline report --input data/features/features_entities_cleaned_demo_mcp_data.json --output-dir reports
```

## 🧪 Testing & CI

Run the full test suite locally with pytest:

```bash
pytest
```

We include a GitHub Actions workflow (`.github/workflows/ci.yml`) that installs dependencies, lints with flake8, runs tests, and builds the package on each push or pull request.

## 🐳 Docker

You can build and run the entire pipeline in a Docker container:

```bash
docker build -t mcptools .
docker run --rm -v $(pwd)/output:/app/output mcptools
```
