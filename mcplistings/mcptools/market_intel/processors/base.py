#!/usr/bin/env python3
"""
Base Processor Module for MCP Market Intelligence

This module provides the BaseProcessor class that all processors inherit from,
providing common functionality for data loading, saving, and metadata handling.
"""

import os
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Union

class BaseProcessor:
    """
    Base class for all processors in the MCP Market Intelligence Pipeline
    
    This class provides common functionality for data loading, saving,
    and metadata handling that is used by all processors.
    """
    
    def __init__(self, output_dir: str, verbose: bool = False):
        """
        Initialize the base processor.
        
        Args:
            output_dir: Directory to save processed data
            verbose: Enable verbose logging
        """
        self.output_dir = output_dir
        self.verbose = verbose
        
        # Configure logger
        self.logger = logging.getLogger(self.__class__.__name__)
        if verbose:
            self.logger.setLevel(logging.DEBUG)
        else:
            self.logger.setLevel(logging.INFO)
        
        # Create output directory if it doesn't exist
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
    def load_data(self, filepath: str) -> Dict[str, Any]:
        """
        Load data from a JSON file.
        
        Args:
            filepath: Path to the input file
            
        Returns:
            Loaded data
        """
        self.logger.debug(f"Loading data from {filepath}")
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            return data
        except Exception as e:
            self.logger.error(f"Error loading data from {filepath}: {e}")
            raise
    
    def save_data(self, data: Dict[str, Any], filename: str, input_metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Save data to a JSON file.
        
        Args:
            data: Data to save
            filename: Name of the output file
            input_metadata: Metadata from the input file
            
        Returns:
            Path to the saved file
        """
        output_path = os.path.join(self.output_dir, filename)
        self.logger.debug(f"Saving data to {output_path}")
        
        # Prepare data structure with metadata
        output_data = {
            "data": data,
            "metadata": self._create_metadata(input_metadata)
        }
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, indent=2, ensure_ascii=False)
            
            return output_path
        except Exception as e:
            self.logger.error(f"Error saving data to {output_path}: {e}")
            raise
    
    def _create_metadata(self, input_metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Create metadata for the output file.
        
        Args:
            input_metadata: Metadata from the input file
            
        Returns:
            Created metadata
        """
        metadata = {
            "processor": self.__class__.__name__,
            "processed_at": datetime.now().isoformat(),
            "version": "0.1.0"
        }
        
        # Add lineage information if input metadata is provided
        if input_metadata:
            metadata["lineage"] = {
                "previous_processor": input_metadata.get("processor"),
                "previous_processed_at": input_metadata.get("processed_at"),
                "source_collector": input_metadata.get("collector"),
                "source_collected_at": input_metadata.get("collected_at")
            }
        
        return metadata
    
    def extract_input_metadata(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract metadata from input data.
        
        Args:
            input_data: Input data
            
        Returns:
            Extracted metadata
        """
        if "metadata" in input_data:
            return input_data["metadata"]
        return {} 