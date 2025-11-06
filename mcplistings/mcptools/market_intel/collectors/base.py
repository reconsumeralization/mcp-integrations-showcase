#!/usr/bin/env python3
"""
Base Collector Module for MCP Market Intelligence

This module provides the foundation for all data collectors in the pipeline.
"""

import os
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Union

class BaseCollector:
    """
    Base class for all data collectors.
    
    This class provides common functionality for collecting data from various sources
    and saving it to files. All specific collectors should inherit from this class.
    """
    
    def __init__(self, output_dir: str, verbose: bool = False):
        """
        Initialize the base collector.
        
        Args:
            output_dir: Directory to save collected data
            verbose: Enable verbose logging
        """
        self.output_dir = output_dir
        self.verbose = verbose
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # Create output directory if it doesn't exist
        Path(output_dir).mkdir(exist_ok=True, parents=True)
        
    def collect(self) -> str:
        """
        Collect data from source. Must be implemented by subclasses.
        
        Returns:
            Path to the saved data file
        """
        raise NotImplementedError("Subclasses must implement the collect method")
        
    def save_data(self, data: Dict[str, Any], filename: str) -> str:
        """
        Save collected data to a JSON file.
        
        Args:
            data: Data to save
            filename: Name of the file to save to
            
        Returns:
            Path to the saved file
        """
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        if self.verbose:
            self.logger.info(f"Data saved to {filepath}")
            
        return filepath
