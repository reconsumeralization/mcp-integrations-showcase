# MCP Market Intelligence

A comprehensive pipeline for collecting, processing, storing, and analyzing market intelligence data related to the MCP ecosystem.

## Architecture

The MCP Market Intelligence pipeline follows a four-stage architecture:

```graphviz
┌───────────────────┐    ┌───────────────────┐    ┌───────────────────┐    ┌───────────────────┐
│     INGEST        │    │     PROCESS       │    │      STORE        │    │     ANALYZE       │
├───────────────────┤    ├───────────────────┤    ├───────────────────┤    ├───────────────────┤
│ - MCP Ecosystem   │    │ - Data Cleaning   │    │ - Raw Data Store  │    │ - Trend Analysis  │
│ - Product Hunt    │    │ - Entity Extract  │    │ - Processed Data  │    │ - Market Reports  │
│ - Real-Time Data  │    │ - Feature Eng.    │    │ - Feature Store   │    │ - Visualizations  │
└───────────────────┘    └───────────────────┘    └───────────────────┘    └───────────────────┘
```

## Features

- **Comprehensive Data Collection**: Gather data from MCP servers, Product Hunt, GitHub, Twitter, and Hacker News
- **Advanced Processing Pipeline**: Clean data, extract entities, and engineer features for analysis
- **Structured Data Storage**: Store data at various processing stages with proper versioning
- **Insightful Analysis**: Generate trends, reports, and visualizations for market intelligence

## Usage

### Command Line

```bash
python examples/run_market_intel_pipeline.py --verbose --reports-dir reports
```

For more options:

```bash
python examples/run_market_intel_pipeline.py --help
```

### Python API

```python
from mcptools.market_intel.pipeline import MarketIntelPipeline

# Initialize the pipeline
pipeline = MarketIntelPipeline(
    data_dir="data",
    reports_dir="reports",
    verbose=True
)

# Run the pipeline
results = pipeline.run_pipeline(
    collect_ecosystem=True,
    collect_product_hunt=True,
    collect_real_time=True,
    max_servers=50,
    report_format="html"
)

# Access the results
for key, value in results.items():
    print(f"{key}: {value}")
```

## Module Structure

```plaintext
mcptools/market_intel/
│
├── __init__.py                   # Package initialization
├── pipeline.py                   # Main pipeline orchestration
├── architecture.md               # Detailed architecture documentation
│
├── collectors/                   # Data collection modules
│   ├── __init__.py
│   ├── base.py                   # Base collector class
│   ├── ecosystem_collector.py    # MCP ecosystem data collector
│   ├── product_hunt_collector.py # Product Hunt data collector
│   └── realtime_collector.py     # Real-time data collector (GitHub, Twitter, HN)
│
├── processors/                   # Data processing modules
│   ├── __init__.py
│   ├── base.py                   # Base processor class
│   ├── data_cleaner.py           # Data cleaning processor
│   ├── entity_extractor.py       # Entity extraction processor
│   └── feature_engineer.py       # Feature engineering processor
│
├── storage/                      # Data storage modules
│   ├── __init__.py
│   └── data_store.py             # Data storage management
│
└── analyzers/                    # Data analysis modules
    ├── __init__.py
    ├── trend_analyzer.py         # Trend analysis
    ├── report_generator.py       # Report generation
    └── visualizer.py             # Visualization creation
```

## Output Examples

### Reports

The pipeline generates comprehensive market intelligence reports in various formats (HTML, Markdown, JSON) that include:

- MCP Ecosystem Growth and Trends
- Technology Adoption Patterns
- Server Category Distribution
- Key Players and Influencers
- Emerging Trends and Opportunities

### Visualizations

The pipeline produces various visualizations:

1. **MCP Ecosystem Growth Chart**: Shows the growth of MCP servers over time
2. **Technology Adoption Sankey Diagram**: Illustrates how technologies flow through the ecosystem
3. **Server Category Distribution**: Displays the distribution of servers by category
4. **Trend Analysis Timeline**: Shows when technologies were adopted and became popular
5. **Feature Correlation Matrix**: Reveals relationships between different features in the ecosystem

## Dependencies

- Python 3.7+
- BeautifulSoup4
- Requests
- Matplotlib
- Pandas
- Numpy

## License

MIT License
