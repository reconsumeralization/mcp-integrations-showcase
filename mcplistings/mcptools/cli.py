#!/usr/bin/env python3
"""
Command-line interface for MCPTools data pipeline stages.
"""
import argparse
import os
from mcptools.market_intel.quick_demo import (
    create_sample_data,
    clean_data,
    extract_entities,
    engineer_features,
    generate_report,
)

def main():
    parser = argparse.ArgumentParser(
        description="MCPTools Data Pipeline CLI"
    )
    subparsers = parser.add_subparsers(dest="command", help="Pipeline commands")

    # create-sample command
    cs_parser = subparsers.add_parser("create-sample", help="Generate sample data file")
    cs_parser.add_argument(
        "--output", "-o", default="data/raw/demo_mcp_data.json",
        help="Output path for the generated sample data file"
    )

    # clean-data command
    clean_parser = subparsers.add_parser("clean-data", help="Clean raw data file")
    clean_parser.add_argument(
        "--input", "-i", required=True,
        help="Input raw data JSON file"
    )
    clean_parser.add_argument(
        "--output-dir", "-o", default="data/processed",
        help="Directory to save cleaned data"
    )

    # extract-entities command
    ext_parser = subparsers.add_parser("extract-entities", help="Extract entities from cleaned data")
    ext_parser.add_argument(
        "--input", "-i", required=True,
        help="Input cleaned data JSON file"
    )
    ext_parser.add_argument(
        "--output-dir", "-o", default="data/processed",
        help="Directory to save entities data"
    )

    # engineer-features command
    feat_parser = subparsers.add_parser("engineer-features", help="Engineer features from entities data")
    feat_parser.add_argument(
        "--input", "-i", required=True,
        help="Input entities data JSON file"
    )
    feat_parser.add_argument(
        "--output-dir", "-o", default="data/features",
        help="Directory to save features data"
    )

    # report command
    rpt_parser = subparsers.add_parser("report", help="Generate report from features data")
    rpt_parser.add_argument(
        "--input", "-i", required=True,
        help="Input features data JSON file"
    )
    rpt_parser.add_argument(
        "--output-dir", "-o", default="reports",
        help="Directory to save report file"
    )

    args = parser.parse_args()

    if args.command == "create-sample":
        path = create_sample_data(args.output)
        print(f"Sample data created at {path}")
    elif args.command == "clean-data":
        path = clean_data(args.input, args.output_dir)
        print(f"Cleaned data saved at {path}")
    elif args.command == "extract-entities":
        path = extract_entities(args.input, args.output_dir)
        print(f"Entities data saved at {path}")
    elif args.command == "engineer-features":
        path = engineer_features(args.input, args.output_dir)
        print(f"Features data saved at {path}")
    elif args.command == "report":
        path = generate_report(args.input, args.output_dir)
        print(f"Report generated at {path}")
    else:
        parser.print_help()
        return 1

    return 0

if __name__ == "__main__":
    exit(main()) 