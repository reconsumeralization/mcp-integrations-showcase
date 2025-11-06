#!/usr/bin/env python3
"""
Component Watcher for MCP Market Intelligence Pipeline

This script monitors and regenerates components based on changes to the architecture.
It acts as a meta-programming layer that ensures all components remain in sync
with the architecture definition.
"""

import os
import sys
import json
import time
import logging
import importlib
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Set, Tuple
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileModifiedEvent

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("ComponentWatcher")

class ComponentTemplate:
    """Base class for component templates."""
    
    @staticmethod
    def generate(component_name: str, module_path: str, **kwargs) -> str:
        """Generate component code."""
        raise NotImplementedError("Subclasses must implement generate method")

class CollectorTemplate(ComponentTemplate):
    """Template for collector components."""
    
    @staticmethod
    def generate(component_name: str, module_path: str, **kwargs) -> str:
        """Generate collector component code."""
        class_name = kwargs.get("class_name", f"{component_name.replace('_', ' ').title().replace(' ', '')}Collector")
        description = kwargs.get("description", f"Collector for {component_name.replace('_', ' ')} data")
        
        code = f'''#!/usr/bin/env python3
"""
{class_name} Module for MCP Market Intelligence

This module provides functionality to collect {component_name.replace('_', ' ')} data.
"""

import os
import json
import logging
import requests
from datetime import datetime
from typing import Dict, List, Any, Optional, Union

from mcptools.market_intel.collectors.base import BaseCollector

class {class_name}(BaseCollector):
    """
    {description}
    
    This class collects data from {component_name.replace('_', ' ')} sources and saves it to files.
    """
    
    def __init__(self, output_dir: str, verbose: bool = False, **kwargs):
        """
        Initialize the {component_name.replace('_', ' ')} collector.
        
        Args:
            output_dir: Directory to save collected data
            verbose: Enable verbose logging
            **kwargs: Additional parameters specific to this collector
        """
        super().__init__(output_dir, verbose)
        
        # TODO: Add additional initialization specific to this collector
        
    def collect(self) -> str:
        """
        Collect {component_name.replace('_', ' ')} data.
        
        Returns:
            Path to the saved data file
        """
        self.logger.info(f"Collecting {component_name.replace('_', ' ')} data")
        
        # TODO: Implement data collection logic
        
        # Example data structure
        collected_data = {{
            "items": [],
            "count": 0,
            "collection_timestamp": datetime.now().isoformat()
        }}
        
        # Save the data
        filename = f"{component_name.replace('_', '-')}_data.json"
        filepath = self.save_data(collected_data, filename)
        
        self.logger.info(f"Collected {{collected_data['count']}} {component_name.replace('_', ' ')} items")
        
        return filepath
'''
        return code

class ProcessorTemplate(ComponentTemplate):
    """Template for processor components."""
    
    @staticmethod
    def generate(component_name: str, module_path: str, **kwargs) -> str:
        """Generate processor component code."""
        class_name = kwargs.get("class_name", f"{component_name.replace('_', ' ').title().replace(' ', '')}")
        description = kwargs.get("description", f"Processor for {component_name.replace('_', ' ')} data")
        
        code = f'''#!/usr/bin/env python3
"""
{class_name} Module for MCP Market Intelligence

This module provides functionality to process data through {component_name.replace('_', ' ')}.
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional, Union

from mcptools.market_intel.processors.base import BaseProcessor

class {class_name}(BaseProcessor):
    """
    {description}
    
    This class processes data using {component_name.replace('_', ' ')} techniques.
    """
    
    def __init__(self, output_dir: str, verbose: bool = False, **kwargs):
        """
        Initialize the {component_name.replace('_', ' ')} processor.
        
        Args:
            output_dir: Directory to save processed data
            verbose: Enable verbose logging
            **kwargs: Additional parameters specific to this processor
        """
        super().__init__(output_dir, verbose)
        
        # TODO: Add additional initialization specific to this processor
        
    def process(self, input_filepath: str) -> str:
        """
        Process data through {component_name.replace('_', ' ')}.
        
        Args:
            input_filepath: Path to the input file
            
        Returns:
            Path to the processed data file
        """
        self.logger.info(f"Processing data with {component_name.replace('_', ' ')}")
        
        # Load input data
        input_data = self.load_data(input_filepath)
        input_metadata = self.extract_input_metadata(input_data)
        
        # Extract actual data
        data = input_data.get("data", {{}})
        
        # TODO: Implement processing logic
        processed_data = {{
            "items": data.get("items", []),
            "count": data.get("count", 0),
            "processing_timestamp": datetime.now().isoformat()
        }}
        
        # Save the processed data
        filename = f"{component_name.replace('_', '-')}_processed.json"
        filepath = self.save_data(processed_data, filename, input_metadata)
        
        self.logger.info(f"Processed {{processed_data['count']}} items")
        
        return filepath
'''
        return code

class AnalyzerTemplate(ComponentTemplate):
    """Template for analyzer components."""
    
    @staticmethod
    def generate(component_name: str, module_path: str, **kwargs) -> str:
        """Generate analyzer component code."""
        class_name = kwargs.get("class_name", f"{component_name.replace('_', ' ').title().replace(' ', '')}")
        description = kwargs.get("description", f"Analyzer for {component_name.replace('_', ' ')} data")
        
        code = f'''#!/usr/bin/env python3
"""
{class_name} Module for MCP Market Intelligence

This module provides functionality to analyze data and generate {component_name.replace('_', ' ')}.
"""

import os
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Union

class {class_name}:
    """
    {description}
    
    This class analyzes data to generate {component_name.replace('_', ' ')}.
    """
    
    def __init__(self, output_dir: str, verbose: bool = False, **kwargs):
        """
        Initialize the {component_name.replace('_', ' ')} analyzer.
        
        Args:
            output_dir: Directory to save analysis outputs
            verbose: Enable verbose logging
            **kwargs: Additional parameters specific to this analyzer
        """
        self.output_dir = output_dir
        self.verbose = verbose
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # Set up logging level based on verbosity
        if verbose:
            self.logger.setLevel(logging.DEBUG)
        else:
            self.logger.setLevel(logging.INFO)
        
        # Create output directory if it doesn't exist
        Path(output_dir).mkdir(exist_ok=True, parents=True)
        
        # TODO: Add additional initialization specific to this analyzer
        
    def analyze(self, input_filepaths: List[str]) -> str:
        """
        Analyze data to generate {component_name.replace('_', ' ')}.
        
        Args:
            input_filepaths: Paths to the input files
            
        Returns:
            Path to the analysis output file
        """
        self.logger.info(f"Analyzing data for {component_name.replace('_', ' ')}")
        
        # TODO: Implement analysis logic
        
        # Example output structure
        output = {{
            "analysis_timestamp": datetime.now().isoformat(),
            "input_files": input_filepaths,
            "results": {{}}
        }}
        
        # Save the output
        filename = f"{component_name.replace('_', '-')}_analysis.json"
        output_filepath = os.path.join(self.output_dir, filename)
        
        with open(output_filepath, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
            
        self.logger.info(f"Analysis saved to {{output_filepath}}")
        
        return output_filepath
'''
        return code

# Template registry
TEMPLATES = {
    "collectors": CollectorTemplate,
    "processors": ProcessorTemplate,
    "analyzers": AnalyzerTemplate
}

class ArchitectureChangeHandler(FileSystemEventHandler):
    """Handler for architecture file changes."""
    
    def __init__(self, base_dir: str, architecture_file: str):
        """
        Initialize the handler.
        
        Args:
            base_dir: Base directory for the pipeline components
            architecture_file: Path to the architecture file
        """
        self.base_dir = Path(base_dir)
        self.architecture_file = Path(architecture_file)
        self.component_registry = self._load_component_registry()
        
    def _load_component_registry(self) -> Dict[str, Any]:
        """
        Load component registry or create a new one if it doesn't exist.
        
        Returns:
            Component registry
        """
        registry_file = self.base_dir / "component_registry.json"
        
        if registry_file.exists():
            with open(registry_file, 'r', encoding='utf-8') as f:
                registry = json.load(f)
            return registry
        else:
            # Create default registry
            registry = {
                "components": {},
                "last_updated": datetime.now().isoformat()
            }
            
            # Save the registry
            with open(registry_file, 'w', encoding='utf-8') as f:
                json.dump(registry, f, indent=2, ensure_ascii=False)
                
            return registry
    
    def _save_component_registry(self, registry: Dict[str, Any]) -> None:
        """
        Save component registry.
        
        Args:
            registry: Component registry to save
        """
        registry_file = self.base_dir / "component_registry.json"
        
        # Update last updated timestamp
        registry["last_updated"] = datetime.now().isoformat()
        
        with open(registry_file, 'w', encoding='utf-8') as f:
            json.dump(registry, f, indent=2, ensure_ascii=False)
    
    def on_modified(self, event):
        """
        Handle file modification events.
        
        Args:
            event: File system event
        """
        if not isinstance(event, FileModifiedEvent):
            return
            
        if Path(event.src_path) == self.architecture_file:
            logger.info(f"Architecture file modified: {event.src_path}")
            self.regenerate_components()
    
    def regenerate_components(self) -> None:
        """Regenerate components based on the architecture."""
        # Parse the architecture file to extract component definitions
        # For now, use a simple approach to identify components
        
        # TODO: Implement more sophisticated architecture parsing
        
        # Generate/update components
        self._ensure_directory_structure()
        self._generate_collectors()
        self._generate_processors()
        self._generate_analyzers()
        
        logger.info("Components regenerated successfully")
    
    def _ensure_directory_structure(self) -> None:
        """Ensure directory structure exists."""
        for component_type in ["collectors", "processors", "storage", "analyzers"]:
            component_dir = self.base_dir / component_type
            component_dir.mkdir(exist_ok=True, parents=True)
            
            # Ensure __init__.py exists
            init_file = component_dir / "__init__.py"
            if not init_file.exists():
                with open(init_file, 'w', encoding='utf-8') as f:
                    f.write(f'"""\n{component_type.capitalize()} module for MCP Market Intelligence Pipeline\n"""\n\n')
    
    def _generate_collectors(self) -> None:
        """Generate collector components."""
        collector_dir = self.base_dir / "collectors"
        
        # Define collector components
        collectors = {
            "ecosystem_collector": {
                "class_name": "MCPEcosystemCollector",
                "description": "Collector for MCP ecosystem data"
            },
            "product_hunt_collector": {
                "class_name": "ProductHuntCollector",
                "description": "Collector for Product Hunt AI tools data"
            },
            "realtime_collector": {
                "class_name": "RealTimeDataCollector",
                "description": "Collector for real-time data from GitHub, Twitter, and Hacker News"
            }
        }
        
        # Generate collector files
        for collector, params in collectors.items():
            collector_file = collector_dir / f"{collector}.py"
            
            # Only generate if file doesn't exist or component has changed
            if not collector_file.exists() or collector not in self.component_registry.get("components", {}):
                code = TEMPLATES["collectors"].generate(
                    collector.replace("_collector", ""),
                    f"mcptools.market_intel.collectors.{collector}",
                    **params
                )
                
                with open(collector_file, 'w', encoding='utf-8') as f:
                    f.write(code)
                
                # Update registry
                if "components" not in self.component_registry:
                    self.component_registry["components"] = {}
                
                self.component_registry["components"][collector] = {
                    "type": "collector",
                    "path": str(collector_file),
                    "class_name": params["class_name"],
                    "last_generated": datetime.now().isoformat()
                }
                
                logger.info(f"Generated collector: {collector}")
        
        # Save registry
        self._save_component_registry(self.component_registry)
    
    def _generate_processors(self) -> None:
        """Generate processor components."""
        processor_dir = self.base_dir / "processors"
        
        # Define processor components
        processors = {
            "data_cleaner": {
                "class_name": "DataCleaner",
                "description": "Processor for cleaning raw data"
            },
            "entity_extractor": {
                "class_name": "EntityExtractor",
                "description": "Processor for extracting entities from data"
            },
            "feature_engineer": {
                "class_name": "FeatureEngineer",
                "description": "Processor for engineering features from data"
            }
        }
        
        # Generate processor files
        for processor, params in processors.items():
            processor_file = processor_dir / f"{processor}.py"
            
            # Only generate if file doesn't exist or component has changed
            if not processor_file.exists() or processor not in self.component_registry.get("components", {}):
                code = TEMPLATES["processors"].generate(
                    processor,
                    f"mcptools.market_intel.processors.{processor}",
                    **params
                )
                
                with open(processor_file, 'w', encoding='utf-8') as f:
                    f.write(code)
                
                # Update registry
                if "components" not in self.component_registry:
                    self.component_registry["components"] = {}
                
                self.component_registry["components"][processor] = {
                    "type": "processor",
                    "path": str(processor_file),
                    "class_name": params["class_name"],
                    "last_generated": datetime.now().isoformat()
                }
                
                logger.info(f"Generated processor: {processor}")
        
        # Save registry
        self._save_component_registry(self.component_registry)
    
    def _generate_analyzers(self) -> None:
        """Generate analyzer components."""
        analyzer_dir = self.base_dir / "analyzers"
        
        # Define analyzer components
        analyzers = {
            "trend_analyzer": {
                "class_name": "TrendAnalyzer",
                "description": "Analyzer for identifying trends in data"
            },
            "report_generator": {
                "class_name": "ReportGenerator",
                "description": "Generator for market intelligence reports"
            },
            "visualizer": {
                "class_name": "Visualizer",
                "description": "Creator of data visualizations"
            }
        }
        
        # Generate analyzer files
        for analyzer, params in analyzers.items():
            analyzer_file = analyzer_dir / f"{analyzer}.py"
            
            # Only generate if file doesn't exist or component has changed
            if not analyzer_file.exists() or analyzer not in self.component_registry.get("components", {}):
                code = TEMPLATES["analyzers"].generate(
                    analyzer,
                    f"mcptools.market_intel.analyzers.{analyzer}",
                    **params
                )
                
                with open(analyzer_file, 'w', encoding='utf-8') as f:
                    f.write(code)
                
                # Update registry
                if "components" not in self.component_registry:
                    self.component_registry["components"] = {}
                
                self.component_registry["components"][analyzer] = {
                    "type": "analyzer",
                    "path": str(analyzer_file),
                    "class_name": params["class_name"],
                    "last_generated": datetime.now().isoformat()
                }
                
                logger.info(f"Generated analyzer: {analyzer}")
        
        # Save registry
        self._save_component_registry(self.component_registry)

def watch_architecture(base_dir: str = "mcptools/market_intel", architecture_file: str = "mcptools/market_intel/architecture.md"):
    """
    Watch architecture file for changes and regenerate components.
    
    Args:
        base_dir: Base directory for the pipeline components
        architecture_file: Path to the architecture file
    """
    logger.info(f"Starting component watcher for {architecture_file}")
    
    # Create handler
    event_handler = ArchitectureChangeHandler(base_dir, architecture_file)
    
    # Generate components on startup
    event_handler.regenerate_components()
    
    # Set up observer
    observer = Observer()
    observer.schedule(event_handler, path=os.path.dirname(architecture_file), recursive=False)
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    
    observer.join()

if __name__ == "__main__":
    # Allow overriding base directory and architecture file from command line
    base_dir = sys.argv[1] if len(sys.argv) > 1 else "mcptools/market_intel"
    architecture_file = sys.argv[2] if len(sys.argv) > 2 else f"{base_dir}/architecture.md"
    
    watch_architecture(base_dir, architecture_file) 