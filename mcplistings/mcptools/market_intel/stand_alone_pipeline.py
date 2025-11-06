#!/usr/bin/env python3
"""
Standalone Pipeline Script for MCP Market Intelligence

This script demonstrates a complete run of the Market Intelligence Pipeline
without requiring the command-line interface.
"""

import os
import sys
import json
import logging
from datetime import datetime
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("StandalonePipeline")

# Ensure the mcptools package is in the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

# Import pipeline components
try:
    from mcptools.market_intel.processors.data_cleaner import DataCleaner
    from mcptools.market_intel.processors.entity_extractor import EntityExtractor
    from mcptools.market_intel.processors.feature_engineer import FeatureEngineer
    from mcptools.market_intel.analyzers.trend_analyzer import TrendAnalyzer
    from mcptools.market_intel.analyzers.report_generator import ReportGenerator
    from mcptools.market_intel.analyzers.visualizer import Visualizer
except ImportError as e:
    logger.error(f"Error importing pipeline components: {e}")
    print(f"Failed to import pipeline components: {e}")
    print("Make sure all required components are properly installed.")
    sys.exit(1)

class StandalonePipeline:
    """
    Standalone pipeline for demonstration purposes.
    
    This class runs a complete pipeline using the sample data.
    """
    
    def __init__(self, data_dir: str = "data", reports_dir: str = "reports", verbose: bool = False):
        """
        Initialize the standalone pipeline.
        
        Args:
            data_dir: Directory for data files
            reports_dir: Directory for reports
            verbose: Enable verbose logging
        """
        self.data_dir = data_dir
        self.reports_dir = reports_dir
        self.verbose = verbose
        
        # Create directories
        self.raw_dir = os.path.join(data_dir, "raw")
        self.processed_dir = os.path.join(data_dir, "processed")
        self.features_dir = os.path.join(data_dir, "features")
        
        for directory in [self.raw_dir, self.processed_dir, self.features_dir, reports_dir]:
            Path(directory).mkdir(parents=True, exist_ok=True)
        
        # Log initialization
        logger.info(f"Initialized standalone pipeline with data_dir={data_dir}, reports_dir={reports_dir}")
    
    def run_pipeline(self):
        """Run the complete pipeline using sample data."""
        print("\n" + "=" * 80)
        print("MCP Market Intelligence Pipeline Demo".center(80))
        print("=" * 80 + "\n")
        
        # Check if sample data exists
        sample_data_path = os.path.join(self.raw_dir, "sample_mcp_data.json")
        if not os.path.exists(sample_data_path):
            self._create_sample_data(sample_data_path)
            logger.info(f"Created sample data at {sample_data_path}")
        
        print(f"[1/5] Using sample data from {sample_data_path}")
        
        # Step 1: Data Cleaning
        print("\n[2/5] Cleaning data...")
        cleaner = DataCleaner(self.processed_dir, self.verbose)
        cleaned_data_path = cleaner.process(sample_data_path)
        print(f"  ✓ Data cleaned: {cleaned_data_path}")
        
        # Step 2: Entity Extraction
        print("\n[3/5] Extracting entities...")
        try:
            extractor = EntityExtractor(self.processed_dir, self.verbose)
            entity_data_path = extractor.process(cleaned_data_path)
            print(f"  ✓ Entities extracted: {entity_data_path}")
        except Exception as e:
            logger.error(f"Error extracting entities: {e}")
            print(f"  ✗ Entity extraction failed: {e}")
            entity_data_path = cleaned_data_path
        
        # Step 3: Feature Engineering
        print("\n[4/5] Engineering features...")
        try:
            engineer = FeatureEngineer(self.features_dir, self.verbose)
            feature_data_path = engineer.process(entity_data_path)
            print(f"  ✓ Features engineered: {feature_data_path}")
        except Exception as e:
            logger.error(f"Error engineering features: {e}")
            print(f"  ✗ Feature engineering failed: {e}")
            feature_data_path = entity_data_path
        
        # Step 4: Analysis and Visualization
        print("\n[5/5] Generating analysis and visualizations...")
        
        # Trend Analysis
        try:
            trend_analyzer = TrendAnalyzer(self.reports_dir, self.verbose)
            trend_report = trend_analyzer.analyze([entity_data_path, feature_data_path])
            print(f"  ✓ Trend analysis completed: {trend_report}")
        except Exception as e:
            logger.error(f"Error analyzing trends: {e}")
            print(f"  ✗ Trend analysis failed: {e}")
            trend_report = None
        
        # Report Generation
        try:
            report_generator = ReportGenerator(self.reports_dir, self.verbose)
            report = report_generator.analyze([entity_data_path, feature_data_path])
            print(f"  ✓ Report generated: {report}")
        except Exception as e:
            logger.error(f"Error generating report: {e}")
            print(f"  ✗ Report generation failed: {e}")
            report = None
        
        # Visualization
        try:
            visualizer = Visualizer(self.reports_dir, self.verbose)
            visualizations = visualizer.analyze([entity_data_path, feature_data_path])
            print(f"  ✓ Visualizations created: {visualizations}")
        except Exception as e:
            logger.error(f"Error creating visualizations: {e}")
            print(f"  ✗ Visualization creation failed: {e}")
            visualizations = None
        
        # Print summary
        print("\n" + "=" * 80)
        print("Pipeline Execution Summary".center(80))
        print("=" * 80)
        print(f"Data Directory: {self.data_dir}")
        print(f"Reports Directory: {self.reports_dir}")
        print(f"Cleaned Data: {os.path.basename(cleaned_data_path)}")
        print(f"Entity Data: {os.path.basename(entity_data_path) if entity_data_path else 'N/A'}")
        print(f"Feature Data: {os.path.basename(feature_data_path) if feature_data_path else 'N/A'}")
        print(f"Trend Report: {os.path.basename(trend_report) if trend_report else 'N/A'}")
        print(f"Main Report: {os.path.basename(report) if report else 'N/A'}")
        print(f"Visualizations: {os.path.basename(visualizations) if visualizations else 'N/A'}")
        print("=" * 80 + "\n")
        
        logger.info("Pipeline execution completed")
    
    def _create_sample_data(self, output_path: str):
        """
        Create sample MCP server data.
        
        Args:
            output_path: Path to save the sample data
        """
        sample_data = {
            "data": {
                "servers": [
                    {
                        "name": "Test Server 1",
                        "url": "http://test1.com",
                        "description": "A test server with custom MCP implementation",
                        "author": "Tester One",
                        "tags": ["test", "demo", "example", "mcp", "custom-protocol"],
                        "technologies": ["python", "json", "api", "websockets"],
                        "added_at": "2025-03-12T15:30:00Z"
                    },
                    {
                        "name": "Test Server 2",
                        "url": "http://test2.com",
                        "description": "Another test server with advanced features",
                        "author": "Tester One",
                        "tags": ["test", "sample", "mcp", "advanced"],
                        "technologies": ["python", "json", "openai"],
                        "added_at": "2025-03-15T10:20:00Z"
                    },
                    {
                        "name": "Claude MCP Server",
                        "url": "http://claude-mcp.com",
                        "description": "MCP server optimized for Claude AI models",
                        "author": "Claude Team",
                        "tags": ["claude", "ai", "mcp", "production"],
                        "technologies": ["python", "typescript", "anthropic-api"],
                        "added_at": "2025-02-20T08:45:00Z"
                    },
                    {
                        "name": "GPT MCP Implementation",
                        "url": "http://gpt-mcp.com",
                        "description": "MCP server for GPT models integration",
                        "author": "GPT Team",
                        "tags": ["gpt", "ai", "mcp", "integration"],
                        "technologies": ["typescript", "openai-api", "azure"],
                        "added_at": "2025-02-25T14:10:00Z"
                    },
                    {
                        "name": "MCP Reference Implementation",
                        "url": "http://mcp-reference.com",
                        "description": "Official reference implementation of MCP protocol",
                        "author": "MCP Working Group",
                        "tags": ["reference", "official", "mcp", "standard"],
                        "technologies": ["python", "json", "websockets", "openapi"],
                        "added_at": "2025-01-15T12:00:00Z"
                    }
                ],
                "count": 5,
                "collection_timestamp": datetime.now().isoformat()
            },
            "metadata": {
                "collected_at": datetime.now().isoformat(),
                "collector": "MCPEcosystemCollector",
                "version": "0.1.0"
            }
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(sample_data, f, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    pipeline = StandalonePipeline(verbose=True)
    pipeline.run_pipeline() 