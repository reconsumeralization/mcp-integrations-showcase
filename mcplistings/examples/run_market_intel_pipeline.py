#!/usr/bin/env python3
"""
MCP Market Intelligence Pipeline Runner

This script demonstrates the complete Market Intelligence Pipeline, from data collection
to insight generation, using the components defined in the architecture.
"""

import os
import sys
import json
import argparse
import logging
from datetime import datetime
from pathlib import Path

# Make sure the mcptools package is in the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from mcptools.market_intel.collectors.ecosystem_collector import MCPEcosystemCollector
from mcptools.market_intel.collectors.product_hunt_collector import ProductHuntCollector
from mcptools.market_intel.collectors.realtime_collector import RealTimeDataCollector
from mcptools.market_intel.processors.data_cleaner import DataCleaner
from mcptools.market_intel.processors.entity_extractor import EntityExtractor
from mcptools.market_intel.processors.feature_engineer import FeatureEngineer
from mcptools.market_intel.storage.data_store import DataStore
from mcptools.market_intel.analyzers.trend_analyzer import TrendAnalyzer
from mcptools.market_intel.analyzers.report_generator import ReportGenerator
from mcptools.market_intel.analyzers.visualizer import Visualizer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("MarketIntelPipeline")

def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="Run the MCP Market Intelligence Pipeline")
    
    parser.add_argument("--data-dir", type=str, default="data",
                        help="Directory to store data files (default: data)")
    parser.add_argument("--reports-dir", type=str, default="reports",
                        help="Directory to store reports (default: reports)")
    parser.add_argument("--stages", type=str, default="all",
                        help="Pipeline stages to run (comma-separated, options: collect,process,analyze,all)")
    parser.add_argument("--sources", type=str, default="all",
                        help="Data sources to collect from (comma-separated, options: mcp,producthunt,realtime,all)")
    parser.add_argument("--max-servers", type=int, default=100,
                        help="Maximum number of servers to collect (default: 100)")
    parser.add_argument("--max-tools", type=int, default=50,
                        help="Maximum number of tools to collect (default: 50)")
    parser.add_argument("--api-key", type=str, default=None,
                        help="API key for Product Hunt (optional)")
    parser.add_argument("--verbose", action="store_true",
                        help="Enable verbose logging")
    
    return parser.parse_args()

def run_collection_stage(args):
    """Run the data collection stage."""
    logger.info("Starting data collection stage")
    
    # Create data directories
    raw_data_dir = os.path.join(args.data_dir, "raw")
    Path(raw_data_dir).mkdir(parents=True, exist_ok=True)
    
    collected_files = []
    
    # Collect MCP ecosystem data
    if args.sources in ["all", "mcp"]:
        logger.info("Collecting MCP ecosystem data")
        collector = MCPEcosystemCollector(raw_data_dir, args.verbose)
        file_path = collector.collect_ecosystem_data(args.max_servers)
        collected_files.append(file_path)
        logger.info(f"MCP ecosystem data collected and saved to {file_path}")
    
    # Collect Product Hunt data
    if args.sources in ["all", "producthunt"]:
        logger.info("Collecting Product Hunt data")
        collector = ProductHuntCollector(raw_data_dir, args.verbose, api_key=args.api_key)
        file_path = collector.collect_ai_tools(args.max_tools)
        collected_files.append(file_path)
        logger.info(f"Product Hunt data collected and saved to {file_path}")
    
    # Collect real-time data
    if args.sources in ["all", "realtime"]:
        logger.info("Collecting real-time data")
        collector = RealTimeDataCollector(raw_data_dir, args.verbose)
        file_path = collector.collect()
        collected_files.append(file_path)
        logger.info(f"Real-time data collected and saved to {file_path}")
    
    return collected_files

def run_processing_stage(args, collected_files):
    """Run the data processing stage."""
    logger.info("Starting data processing stage")
    
    # Create data directories
    processed_data_dir = os.path.join(args.data_dir, "processed")
    features_data_dir = os.path.join(args.data_dir, "features")
    Path(processed_data_dir).mkdir(parents=True, exist_ok=True)
    Path(features_data_dir).mkdir(parents=True, exist_ok=True)
    
    processed_files = []
    feature_files = []
    
    # Process each collected file
    for file_path in collected_files:
        # Clean data
        cleaner = DataCleaner(processed_data_dir, args.verbose)
        processed_file = cleaner.process(file_path)
        processed_files.append(processed_file)
        logger.info(f"Data cleaned and saved to {processed_file}")
        
        # Extract entities
        extractor = EntityExtractor(processed_data_dir, args.verbose)
        entities_file = extractor.process(processed_file)
        processed_files.append(entities_file)
        logger.info(f"Entities extracted and saved to {entities_file}")
        
        # Engineer features
        engineer = FeatureEngineer(features_data_dir, args.verbose)
        features_file = engineer.process(entities_file)
        feature_files.append(features_file)
        logger.info(f"Features engineered and saved to {features_file}")
    
    return processed_files, feature_files

def run_analysis_stage(args, processed_files, feature_files):
    """Run the data analysis stage."""
    logger.info("Starting data analysis stage")
    
    # Create reports directory
    Path(args.reports_dir).mkdir(parents=True, exist_ok=True)
    
    # Initialize data store
    data_store = DataStore(args.data_dir, args.verbose)
    
    # Analyze trends
    trend_analyzer = TrendAnalyzer(args.reports_dir, args.verbose)
    trend_report = trend_analyzer.analyze(processed_files + feature_files)
    logger.info(f"Trend analysis completed and saved to {trend_report}")
    
    # Generate report
    report_generator = ReportGenerator(args.reports_dir, args.verbose)
    report = report_generator.analyze(processed_files + feature_files)
    logger.info(f"Report generated and saved to {report}")
    
    # Create visualizations
    visualizer = Visualizer(args.reports_dir, args.verbose)
    visualizations = visualizer.analyze(processed_files + feature_files)
    logger.info(f"Visualizations created and saved to {visualizations}")
    
    return [trend_report, report, visualizations]

def main():
    """Run the MCP Market Intelligence Pipeline."""
    args = parse_args()
    
    # Print banner
    print("\n" + "=" * 80)
    print("MCP Market Intelligence Pipeline".center(80))
    print("=" * 80 + "\n")
    
    # Get stages to run
    stages = args.stages.lower().split(',')
    all_stages = "all" in stages
    
    # Run collection stage
    collected_files = []
    if all_stages or "collect" in stages:
        collected_files = run_collection_stage(args)
    
    # Run processing stage
    processed_files, feature_files = [], []
    if (all_stages or "process" in stages) and collected_files:
        processed_files, feature_files = run_processing_stage(args, collected_files)
    
    # Run analysis stage
    analysis_results = []
    if all_stages or "analyze" in stages:
        all_input_files = processed_files + feature_files
        if all_input_files:
            analysis_results = run_analysis_stage(args, processed_files, feature_files)
    
    # Print summary
    print("\n" + "=" * 80)
    print("Pipeline Execution Summary".center(80))
    print("=" * 80)
    print(f"Data Directory: {args.data_dir}")
    print(f"Reports Directory: {args.reports_dir}")
    print(f"Collected Files: {len(collected_files)}")
    print(f"Processed Files: {len(processed_files)}")
    print(f"Feature Files: {len(feature_files)}")
    print(f"Analysis Results: {len(analysis_results)}")
    print("=" * 80 + "\n")
    
    return 0

if __name__ == "__main__":
    sys.exit(main()) 