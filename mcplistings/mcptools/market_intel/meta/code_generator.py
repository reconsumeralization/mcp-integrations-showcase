#!/usr/bin/env python3
"""
Code generator for MCP Market Intelligence analyzers and processors.
"""
import os
import argparse
from pathlib import Path

ANALYZER_TEMPLATE = '''from mcptools.market_intel.analyzers.base import BaseAnalyzer


class {class_name}(BaseAnalyzer):
    """{class_name} Analyzer"""
    def __init__(self, data, output_dir, verbose=False):
        super().__init__(data, output_dir, verbose)

    def analyze(self):
        """Perform analysis on data"""
        # TODO: Implement analysis logic
        return {{}}
'''

PROCESSOR_TEMPLATE = '''from mcptools.market_intel.processors.base import BaseProcessor


class {class_name}(BaseProcessor):
    """{class_name} Processor"""
    def __init__(self, output_dir, verbose=False):
        super().__init__(output_dir, verbose)

    def process(self, data):
        """Process input data"""
        # TODO: Implement processing logic
        return {{}}
'''

def main():
    parser = argparse.ArgumentParser(
        description="Generate boilerplate for MCP analyzers or processors"
    )
    parser.add_argument(
        "type", choices=["analyzer", "processor"],
        help="Type of code to generate"
    )
    parser.add_argument(
        "name", help="Name of the class to generate (PascalCase)"
    )
    parser.add_argument(
        "--dir", default="mcptools/market_intel",
        help="Root directory for market_intel package"
    )
    args = parser.parse_args()

    class_name = args.name
    file_name = class_name.lower() + ".py"
    if args.type == "analyzer":
        dest_dir = Path(args.dir) / "analyzers"
        template = ANALYZER_TEMPLATE
    else:
        dest_dir = Path(args.dir) / "processors"
        template = PROCESSOR_TEMPLATE

    dest_dir.mkdir(parents=True, exist_ok=True)
    file_path = dest_dir / file_name
    if file_path.exists():
        print(f"Error: {file_path} already exists.")
        return 1

    content = template.format(class_name=class_name)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"Generated {args.type} at {file_path}")
    return 0

if __name__ == "__main__":
    exit(main()) 