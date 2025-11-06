#!/usr/bin/env python3
"""
Quick MCP Market Intelligence Pipeline Demo

This script provides a simple demonstration of the MCP Market Intelligence 
Pipeline's capabilities without requiring component imports.
"""

import os
import json
import sys
import logging
from datetime import datetime
from pathlib import Path
import argparse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("QuickDemo")

def create_sample_data(output_path: str):
    """Create sample MCP server data."""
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
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(sample_data, f, indent=2, ensure_ascii=False)
    
    logger.info(f"Created sample data at {output_path}")
    return output_path

def clean_data(input_path: str, output_dir: str):
    """Simple data cleaning function."""
    output_path = os.path.join(output_dir, "cleaned_" + os.path.basename(input_path))
    
    # Load input data
    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    servers = data["data"]["servers"]
    
    # Simple cleaning operations
    cleaned_servers = []
    for server in servers:
        # Create a copy of the server with some cleaning
        cleaned_server = server.copy()
        
        # Clean description (remove excessive whitespace)
        if "description" in cleaned_server:
            cleaned_server["description"] = " ".join(cleaned_server["description"].split())
        
        # Ensure tags exist
        if "tags" not in cleaned_server:
            cleaned_server["tags"] = []
        
        # Ensure technologies exist
        if "technologies" not in cleaned_server:
            cleaned_server["technologies"] = []
        
        cleaned_servers.append(cleaned_server)
    
    # Prepare output data
    cleaned_data = {
        "data": {
            "servers": cleaned_servers,
            "count": len(cleaned_servers),
            "cleaning_timestamp": datetime.now().isoformat()
        },
        "metadata": {
            "processor": "DataCleaner",
            "processed_at": datetime.now().isoformat(),
            "version": "0.1.0",
            "lineage": {
                "source_collector": data["metadata"]["collector"],
                "source_collected_at": data["metadata"]["collected_at"]
            }
        }
    }
    
    # Save output data
    os.makedirs(output_dir, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(cleaned_data, f, indent=2, ensure_ascii=False)
    
    logger.info(f"Cleaned data saved to {output_path}")
    return output_path

def extract_entities(input_path: str, output_dir: str):
    """Simple entity extraction function."""
    output_path = os.path.join(output_dir, "entities_" + os.path.basename(input_path))
    
    # Load input data
    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    servers = data["data"]["servers"]
    
    # Extract entities from servers
    processed_servers = []
    for server in servers:
        processed_server = server.copy()
        
        # Extract technologies
        technologies = {
            "languages": [],
            "frameworks": [],
            "libraries": [],
            "tools": []
        }
        
        tech_categories = {
            "languages": ["python", "javascript", "typescript", "java"],
            "frameworks": ["django", "flask", "react", "angular"],
            "libraries": ["openai", "anthropic", "langchain"],
            "tools": ["websockets", "api"]
        }
        
        for tech in server.get("technologies", []):
            tech_lower = tech.lower()
            for category, keywords in tech_categories.items():
                if tech_lower in keywords and tech_lower not in technologies[category]:
                    technologies[category].append(tech_lower)
        
        # Extract organizations (based on "Team" in author)
        organizations = []
        if "author" in server and "Team" in server["author"]:
            organizations.append(server["author"])
        
        # Extract products (based on server name)
        products = []
        if "mcp" in server.get("name", "").lower():
            products.append(server.get("name", ""))
        
        # Extract people (not organizations)
        people = []
        if "author" in server and "Team" not in server["author"] and "Group" not in server["author"]:
            people.append(server["author"])
        
        # Add entities to server
        processed_server["entities"] = {
            "technologies": technologies,
            "organizations": organizations,
            "products": products,
            "people": people
        }
        
        processed_servers.append(processed_server)
    
    # Aggregate entities across all servers
    aggregated_entities = {
        "technologies": {category: {} for category in tech_categories.keys()},
        "organizations": {},
        "products": {},
        "people": {}
    }
    
    for server in processed_servers:
        entities = server["entities"]
        
        # Aggregate technologies
        for category in tech_categories.keys():
            for tech in entities["technologies"].get(category, []):
                if tech in aggregated_entities["technologies"][category]:
                    aggregated_entities["technologies"][category][tech] += 1
                else:
                    aggregated_entities["technologies"][category][tech] = 1
        
        # Aggregate organizations
        for org in entities["organizations"]:
            if org in aggregated_entities["organizations"]:
                aggregated_entities["organizations"][org] += 1
            else:
                aggregated_entities["organizations"][org] = 1
        
        # Aggregate products
        for product in entities["products"]:
            if product in aggregated_entities["products"]:
                aggregated_entities["products"][product] += 1
            else:
                aggregated_entities["products"][product] = 1
        
        # Aggregate people
        for person in entities["people"]:
            if person in aggregated_entities["people"]:
                aggregated_entities["people"][person] += 1
            else:
                aggregated_entities["people"][person] = 1
    
    # Prepare output data
    extracted_data = {
        "data": {
            "servers": processed_servers,
            "entities": aggregated_entities,
            "count": len(processed_servers),
            "extraction_timestamp": datetime.now().isoformat()
        },
        "metadata": {
            "processor": "EntityExtractor",
            "processed_at": datetime.now().isoformat(),
            "version": "0.1.0",
            "lineage": {
                "previous_processor": data["metadata"].get("processor"),
                "previous_processed_at": data["metadata"].get("processed_at"),
                "source_collector": data["metadata"].get("lineage", {}).get("source_collector")
            }
        }
    }
    
    # Save output data
    os.makedirs(output_dir, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(extracted_data, f, indent=2, ensure_ascii=False)
    
    logger.info(f"Entities extracted and saved to {output_path}")
    return output_path

def engineer_features(input_path: str, output_dir: str):
    """Simple feature engineering function."""
    output_path = os.path.join(output_dir, "features_" + os.path.basename(input_path))
    
    # Load input data
    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    servers = data["data"]["servers"]
    entities = data["data"].get("entities", {})
    
    # Engineer features for each server
    engineered_servers = []
    for server in servers:
        engineered_server = server.copy()
        
        # Calculate basic features
        features = {
            "name_length": len(server.get("name", "")),
            "description_length": len(server.get("description", "")),
            "tag_count": len(server.get("tags", [])),
            "technology_count": len(server.get("technologies", [])),
            "has_mcp_tag": 1 if "mcp" in [tag.lower() for tag in server.get("tags", [])] else 0,
            "has_ai_tag": 1 if "ai" in [tag.lower() for tag in server.get("tags", [])] else 0,
            "is_production": 1 if "production" in [tag.lower() for tag in server.get("tags", [])] else 0
        }
        
        # Entity-based features
        if "entities" in server:
            entities = server["entities"]
            tech_count = sum(len(techs) for techs in entities.get("technologies", {}).values())
            features["entity_technology_count"] = tech_count
            features["entity_organization_count"] = len(entities.get("organizations", []))
            features["entity_product_count"] = len(entities.get("products", []))
            features["entity_people_count"] = len(entities.get("people", []))
        
        engineered_server["features"] = features
        engineered_servers.append(engineered_server)
    
    # Compute ecosystem-wide features
    ecosystem_features = {
        "total_servers": len(servers),
        "unique_tag_count": len({tag for server in servers for tag in server.get("tags", [])}),
        "unique_technology_count": len({tech for server in servers for tech in server.get("technologies", [])}),
        "unique_author_count": len({server.get("author", "") for server in servers}),
        "avg_tag_count": sum(len(server.get("tags", [])) for server in servers) / len(servers) if servers else 0,
        "avg_technology_count": sum(len(server.get("technologies", [])) for server in servers) / len(servers) if servers else 0
    }
    
    # Prepare output data
    engineered_data = {
        "data": {
            "servers": engineered_servers,
            "features": ecosystem_features,
            "count": len(engineered_servers),
            "engineering_timestamp": datetime.now().isoformat()
        },
        "metadata": {
            "processor": "FeatureEngineer",
            "processed_at": datetime.now().isoformat(),
            "version": "0.1.0",
            "lineage": {
                "previous_processor": data["metadata"].get("processor"),
                "previous_processed_at": data["metadata"].get("processed_at"),
                "source_collector": data["metadata"].get("lineage", {}).get("source_collector")
            }
        }
    }
    
    # Save output data
    os.makedirs(output_dir, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(engineered_data, f, indent=2, ensure_ascii=False)
    
    logger.info(f"Features engineered and saved to {output_path}")
    return output_path

def generate_report(input_path: str, output_dir: str):
    """Generate a simple report from the data."""
    output_path = os.path.join(output_dir, "mcp_ecosystem_report.md")
    
    # Load input data
    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    servers = data["data"]["servers"]
    ecosystem_features = data["data"]["features"]
    
    # Generate report content
    report = f"""# MCP Ecosystem Analysis Report

## Overview

This report analyzes the MCP ecosystem based on {ecosystem_features["total_servers"]} servers.
It provides insights into the technologies, authors, and patterns observed in the ecosystem.

## Key Metrics

- Total servers: {ecosystem_features["total_servers"]}
- Unique tags: {ecosystem_features["unique_tag_count"]}
- Unique technologies: {ecosystem_features["unique_technology_count"]}
- Unique authors: {ecosystem_features["unique_author_count"]}
- Average tags per server: {ecosystem_features["avg_tag_count"]:.2f}
- Average technologies per server: {ecosystem_features["avg_technology_count"]:.2f}

## Technology Distribution

| Technology | Count |
|------------|-------|
"""
    
    # Collect technology counts
    tech_counts = {}
    for server in servers:
        for tech in server.get("technologies", []):
            if tech in tech_counts:
                tech_counts[tech] += 1
            else:
                tech_counts[tech] = 1
    
    # Sort technologies by count and add to report
    sorted_techs = sorted(tech_counts.items(), key=lambda x: x[1], reverse=True)
    for tech, count in sorted_techs:
        report += f"| {tech} | {count} |\n"
    
    report += f"""
## Tag Distribution

| Tag | Count |
|-----|-------|
"""
    
    # Collect tag counts
    tag_counts = {}
    for server in servers:
        for tag in server.get("tags", []):
            if tag in tag_counts:
                tag_counts[tag] += 1
            else:
                tag_counts[tag] = 1
    
    # Sort tags by count and add to report
    sorted_tags = sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)
    for tag, count in sorted_tags:
        report += f"| {tag} | {count} |\n"
    
    report += f"""
## Author Distribution

| Author | Server Count |
|--------|--------------|
"""
    
    # Collect author counts
    author_counts = {}
    for server in servers:
        author = server.get("author", "Unknown")
        if author in author_counts:
            author_counts[author] += 1
        else:
            author_counts[author] = 1
    
    # Sort authors by count and add to report
    sorted_authors = sorted(author_counts.items(), key=lambda x: x[1], reverse=True)
    for author, count in sorted_authors:
        report += f"| {author} | {count} |\n"
    
    report += f"""
## Server List

| Name | Author | Tags | Technologies |
|------|--------|------|--------------|
"""
    
    # Add server list
    for server in servers:
        name = server.get("name", "Unknown")
        author = server.get("author", "Unknown")
        tags = ", ".join(server.get("tags", []))
        techs = ", ".join(server.get("technologies", []))
        report += f"| {name} | {author} | {tags} | {techs} |\n"
    
    # Save report
    os.makedirs(output_dir, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    logger.info(f"Report generated and saved to {output_path}")
    return output_path

def main():
    parser = argparse.ArgumentParser(description="Quick demo for MCP Market Intelligence pipeline")
    parser.add_argument("--raw-dir", default="data/raw", help="Raw data directory")
    parser.add_argument("--processed-dir", default="data/processed", help="Processed data directory")
    parser.add_argument("--features-dir", default="data/features", help="Features data directory")
    parser.add_argument("--reports-dir", default="reports", help="Reports directory")
    parser.add_argument("--sample-file", default="demo_mcp_data.json", help="Sample data filename")
    args = parser.parse_args()

    raw_dir = args.raw_dir
    processed_dir = args.processed_dir
    features_dir = args.features_dir
    reports_dir = args.reports_dir
    sample_file = args.sample_file

    for directory in [raw_dir, processed_dir, features_dir, reports_dir]:
        os.makedirs(directory, exist_ok=True)

    print("[1/5] Creating sample data...")
    sample_path = os.path.join(raw_dir, sample_file)
    create_sample_data(sample_path)
    print(f"  ✓ Sample data created: {sample_path}")

    print("[2/5] Cleaning data...")
    cleaned_path = clean_data(sample_path, processed_dir)
    print(f"  ✓ Data cleaned: {cleaned_path}")

    print("[3/5] Extracting entities...")
    entity_path = extract_entities(cleaned_path, processed_dir)
    print(f"  ✓ Entities extracted: {entity_path}")

    print("[4/5] Engineering features...")
    features_path = engineer_features(entity_path, features_dir)
    print(f"  ✓ Features engineered: {features_path}")

    print("[5/5] Generating report...")
    report_path = generate_report(features_path, reports_dir)
    print(f"  ✓ Report generated: {report_path}")

if __name__ == "__main__":
    main() 