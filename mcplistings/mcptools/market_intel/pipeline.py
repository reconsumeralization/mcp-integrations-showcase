#!/usr/bin/env python3
"""
Market Intelligence Pipeline for MCP Tools.

This module implements a comprehensive data pipeline for collecting,
processing, storing, and analyzing market intelligence data related
to the MCP ecosystem and related technologies.
"""

import os
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Union

# Import collectors (to be implemented)
from mcptools.market_intel.collectors.ecosystem_collector import MCPEcosystemCollector
from mcptools.market_intel.collectors.product_hunt_collector import ProductHuntCollector
from mcptools.market_intel.collectors.realtime_collector import RealTimeDataCollector

# Import processors (to be implemented)
from mcptools.market_intel.processors.data_cleaner import DataCleaner
from mcptools.market_intel.processors.entity_extractor import EntityExtractor
from mcptools.market_intel.processors.feature_engineer import FeatureEngineer

# Import storage (to be implemented)
from mcptools.market_intel.storage.data_store import DataStore

# Import analyzers (to be implemented)
from mcptools.market_intel.analyzers.trend_analyzer import TrendAnalyzer
from mcptools.market_intel.analyzers.report_generator import ReportGenerator
from mcptools.market_intel.analyzers.visualizer import Visualizer

class MarketIntelPipeline:
    """
    Master orchestrator for the MCP Market Intelligence Pipeline.
    
    This class coordinates the entire workflow from data collection to analysis,
    managing dependencies between components and ensuring proper data flow.
    """
    
    def __init__(self, data_dir: str = "data", reports_dir: str = "reports", 
                 verbose: bool = False, github_token: Optional[str] = None,
                 twitter_token: Optional[str] = None, ph_api_key: Optional[str] = None):
        """
        Initialize the market intelligence pipeline.
        
        Args:
            data_dir: Directory to store data files
            reports_dir: Directory to store reports
            verbose: Enable verbose logging
            github_token: GitHub API token (optional)
            twitter_token: Twitter API token (optional)
            ph_api_key: Product Hunt API key (optional)
        """
        self.data_dir = data_dir
        self.reports_dir = reports_dir
        self.verbose = verbose
        self.github_token = github_token
        self.twitter_token = twitter_token
        self.ph_api_key = ph_api_key
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # Set up logging level based on verbosity
        if verbose:
            self.logger.setLevel(logging.DEBUG)
        else:
            self.logger.setLevel(logging.INFO)
        
        # Create directories
        self.raw_dir = os.path.join(data_dir, "raw")
        self.processed_dir = os.path.join(data_dir, "processed")
        self.features_dir = os.path.join(data_dir, "features")
        
        for directory in [self.raw_dir, self.processed_dir, self.features_dir, reports_dir]:
            Path(directory).mkdir(parents=True, exist_ok=True)
        
        # Initialize data store
        self.data_store = DataStore(data_dir, verbose)
        
        # Initialize component registry
        self.component_registry = {}
        
        # Register components
        self._register_components()
        
    def _register_components(self):
        """Register all pipeline components."""
        # Register collectors
        self.component_registry["ecosystem_collector"] = MCPEcosystemCollector(
            self.raw_dir, self.verbose
        )
        
        self.component_registry["product_hunt_collector"] = ProductHuntCollector(
            self.raw_dir, self.verbose, api_key=self.ph_api_key
        )
        
        self.component_registry["realtime_collector"] = RealTimeDataCollector(
            self.raw_dir, self.verbose, github_token=self.github_token, twitter_api_key=self.twitter_token
        )
        
        # Register processors
        self.component_registry["data_cleaner"] = DataCleaner(
            self.processed_dir, self.verbose
        )
        
        self.component_registry["entity_extractor"] = EntityExtractor(
            self.processed_dir, self.verbose
        )
        
        self.component_registry["feature_engineer"] = FeatureEngineer(
            self.features_dir, self.verbose
        )
        
        # Register analyzers
        self.component_registry["trend_analyzer"] = TrendAnalyzer(
            self.reports_dir, self.verbose
        )
        
        self.component_registry["report_generator"] = ReportGenerator(
            self.reports_dir, self.verbose
        )
        
        self.component_registry["visualizer"] = Visualizer(
            self.reports_dir, self.verbose
        )
    
    def run_pipeline(self, collect_ecosystem: bool = True, collect_product_hunt: bool = True,
                   collect_real_time: bool = True, max_servers: Optional[int] = None,
                   max_tools: int = 100, github_query: str = "mcp protocol",
                   max_repos: int = 50, twitter_query: str = "mcp protocol",
                   max_tweets: int = 100, hackernews_query: str = "mcp protocol",
                   max_items: int = 50, report_format: str = "html") -> Dict[str, Any]:
        """
        Run the complete market intelligence pipeline.
        
        Args:
            collect_ecosystem: Whether to collect MCP ecosystem data
            collect_product_hunt: Whether to collect Product Hunt data
            collect_real_time: Whether to collect real-time data
            max_servers: Maximum number of MCP servers to collect
            max_tools: Maximum number of Product Hunt tools to collect
            github_query: GitHub search query
            max_repos: Maximum number of GitHub repositories to collect
            twitter_query: Twitter search query
            max_tweets: Maximum number of tweets to collect
            hackernews_query: Hacker News search query
            max_items: Maximum number of Hacker News items to collect
            report_format: Output format for the report
            
        Returns:
            Dictionary of generated files
        """
        self.logger.info("Starting market intelligence pipeline")
        
        generated_files = {
            "raw_data": [],
            "processed_data": [],
            "features": [],
            "reports": []
        }
        
        # Stage 1: Collection
        self.logger.info("Stage 1: Data Collection")
        collected_files = self._run_collection_stage(
            collect_ecosystem, collect_product_hunt, collect_real_time,
            max_servers, max_tools, github_query, max_repos,
            twitter_query, max_tweets, hackernews_query, max_items
        )
        generated_files["raw_data"] = collected_files
        
        # Stage 2: Processing
        self.logger.info("Stage 2: Data Processing")
        processed_files, feature_files = self._run_processing_stage(collected_files)
        generated_files["processed_data"] = processed_files
        generated_files["features"] = feature_files
        
        # Stage 3: Analysis
        self.logger.info("Stage 3: Data Analysis")
        report_files = self._run_analysis_stage(
            processed_files, feature_files, report_format
        )
        generated_files["reports"] = report_files
        
        # Log completion
        self.logger.info("Pipeline completed successfully")
        
        return generated_files
    
    def _run_collection_stage(self, collect_ecosystem: bool, collect_product_hunt: bool,
                            collect_real_time: bool, max_servers: Optional[int],
                            max_tools: int, github_query: str, max_repos: int,
                            twitter_query: str, max_tweets: int,
                            hackernews_query: str, max_items: int) -> List[str]:
        """
        Run the data collection stage.
        
        Args:
            collect_ecosystem: Whether to collect MCP ecosystem data
            collect_product_hunt: Whether to collect Product Hunt data
            collect_real_time: Whether to collect real-time data
            max_servers: Maximum number of MCP servers to collect
            max_tools: Maximum number of Product Hunt tools to collect
            github_query: GitHub search query
            max_repos: Maximum number of GitHub repositories to collect
            twitter_query: Twitter search query
            max_tweets: Maximum number of tweets to collect
            hackernews_query: Hacker News search query
            max_items: Maximum number of Hacker News items to collect
            
        Returns:
            List of collected data files
        """
        collected_files = []
        
        # Collect MCP ecosystem data
        if collect_ecosystem:
            self.logger.info("Collecting MCP ecosystem data")
            collector = self.component_registry["ecosystem_collector"]
            file_path = collector.collect_ecosystem_data(max_servers)
            collected_files.append(file_path)
            self.logger.info(f"MCP ecosystem data collected and saved to {file_path}")
        
        # Collect Product Hunt data
        if collect_product_hunt:
            self.logger.info("Collecting Product Hunt data")
            collector = self.component_registry["product_hunt_collector"]
            file_path = collector.collect_ai_tools(max_tools)
            collected_files.append(file_path)
            self.logger.info(f"Product Hunt data collected and saved to {file_path}")
        
        # Collect real-time data
        if collect_real_time:
            self.logger.info("Collecting real-time data")
            collector = self.component_registry["realtime_collector"]
            file_path = collector.collect()
            collected_files.append(file_path)
            self.logger.info(f"Real-time data collected and saved to {file_path}")
        
        return collected_files
    
    def _run_processing_stage(self, collected_files: List[str]) -> tuple[List[str], List[str]]:
        """
        Run the data processing stage.
        
        Args:
            collected_files: List of collected data files
            
        Returns:
            Tuple of (processed_files, feature_files)
        """
        processed_files = []
        feature_files = []
        
        # Process each collected file
        for file_path in collected_files:
            # Skip if file doesn't exist
            if not os.path.exists(file_path):
                self.logger.warning(f"Skipping non-existent file: {file_path}")
                continue
            
            # Clean data
            cleaner = self.component_registry["data_cleaner"]
            processed_file = cleaner.process(file_path)
            processed_files.append(processed_file)
            self.logger.info(f"Data cleaned and saved to {processed_file}")
            
            # Extract entities
            extractor = self.component_registry["entity_extractor"]
            entities_file = extractor.process(processed_file)
            processed_files.append(entities_file)
            self.logger.info(f"Entities extracted and saved to {entities_file}")
            
            # Engineer features
            engineer = self.component_registry["feature_engineer"]
            features_file = engineer.process(entities_file)
            feature_files.append(features_file)
            self.logger.info(f"Features engineered and saved to {features_file}")
        
        return processed_files, feature_files
    
    def _run_analysis_stage(self, processed_files: List[str], feature_files: List[str], 
                          report_format: str) -> List[str]:
        """
        Run the data analysis stage.
        
        Args:
            processed_files: List of processed data files
            feature_files: List of feature data files
            report_format: Output format for the report
            
        Returns:
            List of generated report files
        """
        report_files = []
        
        # Analyze trends
        trend_analyzer = self.component_registry["trend_analyzer"]
        trend_report = trend_analyzer.analyze(processed_files + feature_files)
        report_files.append(trend_report)
        self.logger.info(f"Trend analysis completed and saved to {trend_report}")
        
        # Generate report
        report_generator = self.component_registry["report_generator"]
        report = report_generator.analyze(processed_files + feature_files)
        report_files.append(report)
        self.logger.info(f"Report generated and saved to {report}")
        
        # Create visualizations
        visualizer = self.component_registry["visualizer"]
        visualizations = visualizer.analyze(processed_files + feature_files)
        report_files.append(visualizations)
        self.logger.info(f"Visualizations created and saved to {visualizations}")
        
        return report_files 