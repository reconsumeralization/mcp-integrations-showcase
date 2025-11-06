#!/usr/bin/env python3
"""
Data Store Module for MCP Market Intelligence

This module provides a centralized system for storing and retrieving data
at various stages of the pipeline.
"""

import os
import json
import shutil
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Union, Tuple

class DataStore:
    """
    Data storage management system for the MCP Market Intelligence Pipeline.
    
    This class handles storing and retrieving data at various stages of the pipeline,
    including raw data, processed data, and feature data. It also provides versioning
    capabilities to enable reproducibility and data lineage tracking.
    """
    
    def __init__(self, base_dir: str, verbose: bool = False):
        """
        Initialize the data store.
        
        Args:
            base_dir: Base directory for storing data
            verbose: Enable verbose logging
        """
        self.base_dir = Path(base_dir)
        self.verbose = verbose
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # Set up logging level based on verbosity
        if verbose:
            self.logger.setLevel(logging.DEBUG)
        else:
            self.logger.setLevel(logging.INFO)
        
        # Define subdirectories
        self.raw_dir = self.base_dir / "raw"
        self.processed_dir = self.base_dir / "processed"
        self.features_dir = self.base_dir / "features"
        
        # Create directories if they don't exist
        for directory in [self.raw_dir, self.processed_dir, self.features_dir]:
            directory.mkdir(exist_ok=True, parents=True)
        
        # Initialize data registry
        self.registry_file = self.base_dir / "registry.json"
        self.registry = self._load_registry()
        
        if self.verbose:
            self.logger.debug(f"Initialized DataStore with base_dir={base_dir}")
    
    def _load_registry(self) -> Dict[str, Any]:
        """
        Load the data registry or create a new one if it doesn't exist.
        
        Returns:
            Data registry
        """
        if self.registry_file.exists():
            with open(self.registry_file, 'r', encoding='utf-8') as f:
                registry = json.load(f)
                
            if self.verbose:
                self.logger.debug(f"Loaded registry from {self.registry_file}")
                
            return registry
        else:
            registry = {
                "raw": {},
                "processed": {},
                "features": {},
                "last_updated": datetime.now().isoformat()
            }
            
            self._save_registry(registry)
            
            if self.verbose:
                self.logger.debug(f"Created new registry at {self.registry_file}")
                
            return registry
    
    def _save_registry(self, registry: Dict[str, Any]) -> None:
        """
        Save the data registry.
        
        Args:
            registry: Data registry to save
        """
        # Update last updated timestamp
        registry["last_updated"] = datetime.now().isoformat()
        
        with open(self.registry_file, 'w', encoding='utf-8') as f:
            json.dump(registry, f, indent=2, ensure_ascii=False)
            
        if self.verbose:
            self.logger.debug(f"Saved registry to {self.registry_file}")
    
    def store_raw_data(self, data: Dict[str, Any], dataset_name: str) -> str:
        """
        Store raw data with versioning.
        
        Args:
            data: Data to store
            dataset_name: Name of the dataset
            
        Returns:
            Path to the stored data file
        """
        # Generate timestamp for versioning
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        
        # Create filename with version
        filename = f"{dataset_name}_{timestamp}.json"
        filepath = self.raw_dir / filename
        
        # Add metadata to the data
        data_with_metadata = {
            "metadata": {
                "stored_at": datetime.now().isoformat(),
                "dataset_name": dataset_name,
                "version": timestamp,
                "store_type": "raw"
            },
            "data": data
        }
        
        # Save the data
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data_with_metadata, f, indent=2, ensure_ascii=False)
        
        # Update registry
        if dataset_name not in self.registry["raw"]:
            self.registry["raw"][dataset_name] = []
        
        self.registry["raw"][dataset_name].append({
            "version": timestamp,
            "filepath": str(filepath),
            "stored_at": datetime.now().isoformat()
        })
        
        self._save_registry(self.registry)
        
        if self.verbose:
            self.logger.debug(f"Stored raw data for {dataset_name} at {filepath}")
        
        return str(filepath)
    
    def store_processed_data(self, data: Dict[str, Any], dataset_name: str, 
                           source_dataset: Optional[str] = None, 
                           source_version: Optional[str] = None) -> str:
        """
        Store processed data with versioning and data lineage.
        
        Args:
            data: Data to store
            dataset_name: Name of the dataset
            source_dataset: Name of the source dataset
            source_version: Version of the source dataset
            
        Returns:
            Path to the stored data file
        """
        # Generate timestamp for versioning
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        
        # Create filename with version
        filename = f"{dataset_name}_{timestamp}.json"
        filepath = self.processed_dir / filename
        
        # Add metadata to the data
        metadata = {
            "stored_at": datetime.now().isoformat(),
            "dataset_name": dataset_name,
            "version": timestamp,
            "store_type": "processed"
        }
        
        # Add source information if provided
        if source_dataset and source_version:
            metadata["source"] = {
                "dataset_name": source_dataset,
                "version": source_version
            }
        
        data_with_metadata = {
            "metadata": metadata,
            "data": data
        }
        
        # Save the data
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data_with_metadata, f, indent=2, ensure_ascii=False)
        
        # Update registry
        if dataset_name not in self.registry["processed"]:
            self.registry["processed"][dataset_name] = []
        
        registry_entry = {
            "version": timestamp,
            "filepath": str(filepath),
            "stored_at": datetime.now().isoformat()
        }
        
        # Add source information if provided
        if source_dataset and source_version:
            registry_entry["source"] = {
                "dataset_name": source_dataset,
                "version": source_version
            }
        
        self.registry["processed"][dataset_name].append(registry_entry)
        
        self._save_registry(self.registry)
        
        if self.verbose:
            self.logger.debug(f"Stored processed data for {dataset_name} at {filepath}")
        
        return str(filepath)
    
    def store_feature_data(self, data: Dict[str, Any], dataset_name: str, 
                         source_dataset: Optional[str] = None, 
                         source_version: Optional[str] = None) -> str:
        """
        Store feature data with versioning and data lineage.
        
        Args:
            data: Data to store
            dataset_name: Name of the dataset
            source_dataset: Name of the source dataset
            source_version: Version of the source dataset
            
        Returns:
            Path to the stored data file
        """
        # Generate timestamp for versioning
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        
        # Create filename with version
        filename = f"{dataset_name}_{timestamp}.json"
        filepath = self.features_dir / filename
        
        # Add metadata to the data
        metadata = {
            "stored_at": datetime.now().isoformat(),
            "dataset_name": dataset_name,
            "version": timestamp,
            "store_type": "features"
        }
        
        # Add source information if provided
        if source_dataset and source_version:
            metadata["source"] = {
                "dataset_name": source_dataset,
                "version": source_version
            }
        
        data_with_metadata = {
            "metadata": metadata,
            "data": data
        }
        
        # Save the data
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data_with_metadata, f, indent=2, ensure_ascii=False)
        
        # Update registry
        if dataset_name not in self.registry["features"]:
            self.registry["features"][dataset_name] = []
        
        registry_entry = {
            "version": timestamp,
            "filepath": str(filepath),
            "stored_at": datetime.now().isoformat()
        }
        
        # Add source information if provided
        if source_dataset and source_version:
            registry_entry["source"] = {
                "dataset_name": source_dataset,
                "version": source_version
            }
        
        self.registry["features"][dataset_name].append(registry_entry)
        
        self._save_registry(self.registry)
        
        if self.verbose:
            self.logger.debug(f"Stored feature data for {dataset_name} at {filepath}")
        
        return str(filepath)
    
    def get_latest_version(self, dataset_name: str, store_type: str = "raw") -> Optional[str]:
        """
        Get the latest version of a dataset.
        
        Args:
            dataset_name: Name of the dataset
            store_type: Type of data store (raw, processed, features)
            
        Returns:
            Latest version of the dataset or None if dataset doesn't exist
        """
        if store_type not in ["raw", "processed", "features"]:
            raise ValueError(f"Invalid store type: {store_type}. Must be one of: raw, processed, features")
        
        if dataset_name not in self.registry[store_type] or not self.registry[store_type][dataset_name]:
            return None
        
        # Get the latest version based on stored_at timestamp
        versions = self.registry[store_type][dataset_name]
        latest = max(versions, key=lambda v: v["stored_at"])
        
        return latest["version"]
    
    def get_dataset_path(self, dataset_name: str, version: Optional[str] = None, 
                       store_type: str = "raw") -> Optional[str]:
        """
        Get the path to a dataset.
        
        Args:
            dataset_name: Name of the dataset
            version: Version of the dataset (uses latest if None)
            store_type: Type of data store (raw, processed, features)
            
        Returns:
            Path to the dataset or None if dataset doesn't exist
        """
        if store_type not in ["raw", "processed", "features"]:
            raise ValueError(f"Invalid store type: {store_type}. Must be one of: raw, processed, features")
        
        if dataset_name not in self.registry[store_type] or not self.registry[store_type][dataset_name]:
            return None
        
        if version is None:
            # Get the latest version
            version = self.get_latest_version(dataset_name, store_type)
            
            if version is None:
                return None
        
        # Find the dataset with the specified version
        for dataset in self.registry[store_type][dataset_name]:
            if dataset["version"] == version:
                return dataset["filepath"]
        
        return None
    
    def load_dataset(self, dataset_name: str, version: Optional[str] = None, 
                   store_type: str = "raw") -> Optional[Dict[str, Any]]:
        """
        Load a dataset.
        
        Args:
            dataset_name: Name of the dataset
            version: Version of the dataset (uses latest if None)
            store_type: Type of data store (raw, processed, features)
            
        Returns:
            Dataset or None if dataset doesn't exist
        """
        filepath = self.get_dataset_path(dataset_name, version, store_type)
        
        if filepath is None:
            return None
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        if self.verbose:
            self.logger.debug(f"Loaded dataset {dataset_name} (version {version}) from {filepath}")
            
        return data
    
    def get_dataset_versions(self, dataset_name: str, store_type: str = "raw") -> List[Dict[str, Any]]:
        """
        Get all versions of a dataset.
        
        Args:
            dataset_name: Name of the dataset
            store_type: Type of data store (raw, processed, features)
            
        Returns:
            List of dataset versions
        """
        if store_type not in ["raw", "processed", "features"]:
            raise ValueError(f"Invalid store type: {store_type}. Must be one of: raw, processed, features")
        
        if dataset_name not in self.registry[store_type]:
            return []
        
        return self.registry[store_type][dataset_name]
    
    def get_datasets(self, store_type: str = "raw") -> List[str]:
        """
        Get all datasets in a store.
        
        Args:
            store_type: Type of data store (raw, processed, features)
            
        Returns:
            List of dataset names
        """
        if store_type not in ["raw", "processed", "features"]:
            raise ValueError(f"Invalid store type: {store_type}. Must be one of: raw, processed, features")
        
        return list(self.registry[store_type].keys()) 