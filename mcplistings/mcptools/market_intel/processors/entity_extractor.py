#!/usr/bin/env python3
"""
EntityExtractor Module for MCP Market Intelligence

This module provides functionality to extract entities from cleaned data
such as technologies, organizations, products, and people.
"""

import os
import json
import logging
import re
from datetime import datetime
from typing import Dict, List, Any, Optional, Union, Set

from mcptools.market_intel.processors.base import BaseProcessor

class EntityExtractor(BaseProcessor):
    """
    Processor for extracting entities from data
    
    This class extracts entities such as technologies, organizations,
    products, and people from cleaned data for further analysis.
    """
    
    def __init__(self, output_dir: str, verbose: bool = False, **kwargs):
        """
        Initialize the entity extractor.
        
        Args:
            output_dir: Directory to save processed data
            verbose: Enable verbose logging
            **kwargs: Additional parameters specific to this processor
        """
        super().__init__(output_dir, verbose)
        
        # Configure entity extraction options
        self.extract_technologies = kwargs.get("extract_technologies", True)
        self.extract_organizations = kwargs.get("extract_organizations", True)
        self.extract_products = kwargs.get("extract_products", True)
        self.extract_people = kwargs.get("extract_people", True)
        
        # Load entity dictionaries
        self.tech_keywords = {
            "languages": ["python", "javascript", "typescript", "java", "c++", "rust", 
                        "go", "ruby", "php", "swift", "kotlin", "c#", "dart"],
            "frameworks": ["react", "vue", "angular", "svelte", "django", "flask", 
                        "fastapi", "express", "spring", "rails", "laravel"],
            "libraries": ["tensorflow", "pytorch", "numpy", "pandas", "scikit-learn", 
                        "openai", "anthropic", "huggingface", "langchain"],
            "platforms": ["aws", "azure", "gcp", "heroku", "vercel", "netlify", 
                        "cloudflare", "digital ocean", "github", "gitlab"],
            "databases": ["postgresql", "mysql", "mongodb", "sqlite", "redis", 
                        "dynamodb", "firestore", "supabase", "prisma"],
            "tools": ["docker", "kubernetes", "terraform", "ansible", "github actions", 
                    "jenkins", "travis", "circleci", "webpack", "vite", "rollup"]
        }
        
    def process(self, input_filepath: str) -> str:
        """
        Extract entities from cleaned data.
        
        Args:
            input_filepath: Path to the input file
            
        Returns:
            Path to the processed data file
        """
        self.logger.info(f"Extracting entities from {input_filepath}")
        
        # Load input data
        input_data = self.load_data(input_filepath)
        input_metadata = self.extract_input_metadata(input_data)
        
        # Extract actual data
        data = input_data.get("data", {})
        
        # Extract entities based on the data structure
        extracted_data = self._extract_entities(data)
        
        # Create output file name based on input
        input_filename = os.path.basename(input_filepath)
        output_filename = f"entities_{input_filename}"
        
        # Save the processed data
        output_filepath = self.save_data(extracted_data, output_filename, input_metadata)
        
        self.logger.info(f"Entities extracted and saved to {output_filepath}")
        
        return output_filepath
    
    def _extract_entities(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract entities from the data based on its structure.
        
        Args:
            data: Data to process
            
        Returns:
            Processed data with extracted entities
        """
        # Copy the data to avoid modifying the original
        extracted = data.copy()
        
        # Extract entities based on the data structure
        if "servers" in extracted:
            extracted["servers"] = self._extract_server_entities(extracted["servers"])
            extracted["entities"] = self._aggregate_server_entities(extracted["servers"])
        elif "tools" in extracted:
            extracted["tools"] = self._extract_tool_entities(extracted["tools"])
            extracted["entities"] = self._aggregate_tool_entities(extracted["tools"])
        elif "github" in extracted or "twitter" in extracted or "hackernews" in extracted:
            # Extract entities from real-time data sources
            entities = {}
            
            if "github" in extracted:
                github_entities = self._extract_github_entities(extracted["github"])
                extracted["github"]["entities"] = github_entities
                self._merge_entities(entities, github_entities)
            
            if "twitter" in extracted:
                twitter_entities = self._extract_twitter_entities(extracted["twitter"])
                extracted["twitter"]["entities"] = twitter_entities
                self._merge_entities(entities, twitter_entities)
            
            if "hackernews" in extracted:
                hn_entities = self._extract_hackernews_entities(extracted["hackernews"])
                extracted["hackernews"]["entities"] = hn_entities
                self._merge_entities(entities, hn_entities)
            
            extracted["entities"] = entities
        
        # Add extraction timestamp
        extracted["extraction_timestamp"] = datetime.now().isoformat()
        
        return extracted
    
    def _extract_server_entities(self, servers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract entities from server data.
        
        Args:
            servers: List of server data
            
        Returns:
            Server data with extracted entities
        """
        processed_servers = []
        
        for server in servers:
            # Create a copy of the server
            processed_server = server.copy()
            
            # Extract entities
            entities = {
                "technologies": self._extract_technologies(server),
                "organizations": self._extract_organizations(server),
                "products": self._extract_products(server),
                "people": self._extract_people(server)
            }
            
            # Add entities to the server
            processed_server["entities"] = entities
            
            processed_servers.append(processed_server)
        
        return processed_servers
    
    def _aggregate_server_entities(self, servers: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregate entities from all servers.
        
        Args:
            servers: List of server data with extracted entities
            
        Returns:
            Aggregated entities
        """
        aggregated = {
            "technologies": {},
            "organizations": {},
            "products": {},
            "people": {}
        }
        
        # Aggregate entities from all servers
        for server in servers:
            if "entities" in server:
                entities = server["entities"]
                
                # Aggregate technologies
                for tech_type, techs in entities.get("technologies", {}).items():
                    if tech_type not in aggregated["technologies"]:
                        aggregated["technologies"][tech_type] = {}
                    
                    for tech in techs:
                        if tech in aggregated["technologies"][tech_type]:
                            aggregated["technologies"][tech_type][tech] += 1
                        else:
                            aggregated["technologies"][tech_type][tech] = 1
                
                # Aggregate organizations
                for org in entities.get("organizations", []):
                    if org in aggregated["organizations"]:
                        aggregated["organizations"][org] += 1
                    else:
                        aggregated["organizations"][org] = 1
                
                # Aggregate products
                for product in entities.get("products", []):
                    if product in aggregated["products"]:
                        aggregated["products"][product] += 1
                    else:
                        aggregated["products"][product] = 1
                
                # Aggregate people
                for person in entities.get("people", []):
                    if person in aggregated["people"]:
                        aggregated["people"][person] += 1
                    else:
                        aggregated["people"][person] = 1
        
        return aggregated
    
    def _extract_tool_entities(self, tools: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract entities from tool data.
        
        Args:
            tools: List of tool data
            
        Returns:
            Tool data with extracted entities
        """
        processed_tools = []
        
        for tool in tools:
            # Create a copy of the tool
            processed_tool = tool.copy()
            
            # Extract entities
            entities = {
                "technologies": self._extract_technologies(tool),
                "organizations": self._extract_organizations(tool),
                "products": self._extract_products(tool),
                "people": self._extract_people(tool)
            }
            
            # Add entities to the tool
            processed_tool["entities"] = entities
            
            processed_tools.append(processed_tool)
        
        return processed_tools
    
    def _aggregate_tool_entities(self, tools: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregate entities from all tools.
        
        Args:
            tools: List of tool data with extracted entities
            
        Returns:
            Aggregated entities
        """
        # Similar to _aggregate_server_entities
        aggregated = {
            "technologies": {},
            "organizations": {},
            "products": {},
            "people": {}
        }
        
        # Aggregate entities from all tools
        for tool in tools:
            if "entities" in tool:
                entities = tool["entities"]
                
                # Aggregate technologies
                for tech_type, techs in entities.get("technologies", {}).items():
                    if tech_type not in aggregated["technologies"]:
                        aggregated["technologies"][tech_type] = {}
                    
                    for tech in techs:
                        if tech in aggregated["technologies"][tech_type]:
                            aggregated["technologies"][tech_type][tech] += 1
                        else:
                            aggregated["technologies"][tech_type][tech] = 1
                
                # Aggregate organizations
                for org in entities.get("organizations", []):
                    if org in aggregated["organizations"]:
                        aggregated["organizations"][org] += 1
                    else:
                        aggregated["organizations"][org] = 1
                
                # Aggregate products
                for product in entities.get("products", []):
                    if product in aggregated["products"]:
                        aggregated["products"][product] += 1
                    else:
                        aggregated["products"][product] = 1
                
                # Aggregate people
                for person in entities.get("people", []):
                    if person in aggregated["people"]:
                        aggregated["people"][person] += 1
                    else:
                        aggregated["people"][person] = 1
        
        return aggregated
    
    def _extract_github_entities(self, github_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract entities from GitHub data.
        
        Args:
            github_data: GitHub data
            
        Returns:
            Extracted entities
        """
        entities = {
            "technologies": {"languages": {}, "frameworks": {}, "libraries": {}, 
                           "platforms": {}, "databases": {}, "tools": {}},
            "organizations": {},
            "products": {},
            "people": {}
        }
        
        # Extract from repositories
        for repo in github_data.get("repositories", []):
            # Extract technologies from repository language
            language = repo.get("language", "").lower()
            if language and language in self.tech_keywords["languages"]:
                if language in entities["technologies"]["languages"]:
                    entities["technologies"]["languages"][language] += 1
                else:
                    entities["technologies"]["languages"][language] = 1
            
            # Extract technologies from topics
            self._extract_technologies_from_topics(repo.get("topics", []), entities["technologies"])
            
            # Extract organizations from repository name
            full_name = repo.get("full_name", "")
            if "/" in full_name:
                org = full_name.split("/")[0]
                if org in entities["organizations"]:
                    entities["organizations"][org] += 1
                else:
                    entities["organizations"][org] = 1
            
            # Extract people from commit authors
            for commit in github_data.get("commits", []):
                author = commit.get("author", "")
                if author and author not in entities["people"]:
                    entities["people"][author] = 1
                elif author:
                    entities["people"][author] += 1
        
        return entities
    
    def _extract_twitter_entities(self, twitter_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract entities from Twitter data.
        
        Args:
            twitter_data: Twitter data
            
        Returns:
            Extracted entities
        """
        entities = {
            "technologies": {"languages": {}, "frameworks": {}, "libraries": {}, 
                           "platforms": {}, "databases": {}, "tools": {}},
            "organizations": {},
            "products": {},
            "people": {}
        }
        
        # Extract from tweets
        for tweet in twitter_data.get("tweets", []):
            # Extract technologies from tweet text
            text = tweet.get("text", "").lower()
            self._extract_technologies_from_text(text, entities["technologies"])
            
            # Extract organizations and products from tweet text
            orgs_and_products = self._extract_orgs_and_products_from_text(text)
            
            for org in orgs_and_products["organizations"]:
                if org in entities["organizations"]:
                    entities["organizations"][org] += 1
                else:
                    entities["organizations"][org] = 1
            
            for product in orgs_and_products["products"]:
                if product in entities["products"]:
                    entities["products"][product] += 1
                else:
                    entities["products"][product] = 1
            
            # Extract people from tweet user
            user = tweet.get("user", {})
            name = user.get("name", "")
            if name and name not in entities["people"]:
                entities["people"][name] = 1
            elif name:
                entities["people"][name] += 1
        
        return entities
    
    def _extract_hackernews_entities(self, hackernews_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract entities from Hacker News data.
        
        Args:
            hackernews_data: Hacker News data
            
        Returns:
            Extracted entities
        """
        entities = {
            "technologies": {"languages": {}, "frameworks": {}, "libraries": {}, 
                           "platforms": {}, "databases": {}, "tools": {}},
            "organizations": {},
            "products": {},
            "people": {}
        }
        
        # Extract from stories
        for story in hackernews_data.get("stories", []):
            # Extract technologies from story title
            title = story.get("title", "").lower()
            self._extract_technologies_from_text(title, entities["technologies"])
            
            # Extract organizations and products from story title
            orgs_and_products = self._extract_orgs_and_products_from_text(title)
            
            for org in orgs_and_products["organizations"]:
                if org in entities["organizations"]:
                    entities["organizations"][org] += 1
                else:
                    entities["organizations"][org] = 1
            
            for product in orgs_and_products["products"]:
                if product in entities["products"]:
                    entities["products"][product] += 1
                else:
                    entities["products"][product] = 1
            
            # Extract people from story author
            author = story.get("author", "")
            if author and author not in entities["people"]:
                entities["people"][author] = 1
            elif author:
                entities["people"][author] += 1
        
        # Extract from comments
        for comment in hackernews_data.get("comments", []):
            # Extract technologies from comment text
            text = comment.get("text", "").lower()
            self._extract_technologies_from_text(text, entities["technologies"])
            
            # Extract people from comment author
            author = comment.get("author", "")
            if author and author not in entities["people"]:
                entities["people"][author] = 1
            elif author:
                entities["people"][author] += 1
        
        return entities
    
    def _merge_entities(self, target: Dict[str, Any], source: Dict[str, Any]) -> None:
        """
        Merge source entities into target entities.
        
        Args:
            target: Target entities
            source: Source entities
        """
        # Merge technologies
        if "technologies" not in target:
            target["technologies"] = {}
        
        for tech_type, techs in source.get("technologies", {}).items():
            if tech_type not in target["technologies"]:
                target["technologies"][tech_type] = {}
            
            for tech, count in techs.items():
                if tech in target["technologies"][tech_type]:
                    target["technologies"][tech_type][tech] += count
                else:
                    target["technologies"][tech_type][tech] = count
        
        # Merge organizations
        if "organizations" not in target:
            target["organizations"] = {}
        
        for org, count in source.get("organizations", {}).items():
            if org in target["organizations"]:
                target["organizations"][org] += count
            else:
                target["organizations"][org] = count
        
        # Merge products
        if "products" not in target:
            target["products"] = {}
        
        for product, count in source.get("products", {}).items():
            if product in target["products"]:
                target["products"][product] += count
            else:
                target["products"][product] = count
        
        # Merge people
        if "people" not in target:
            target["people"] = {}
        
        for person, count in source.get("people", {}).items():
            if person in target["people"]:
                target["people"][person] += count
            else:
                target["people"][person] = count
    
    def _extract_technologies(self, data: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        Extract technologies from data.
        
        Args:
            data: Data to process
            
        Returns:
            Extracted technologies
        """
        technologies = {
            "languages": [],
            "frameworks": [],
            "libraries": [],
            "platforms": [],
            "databases": [],
            "tools": []
        }
        
        # Extract from explicit technologies field
        if "technologies" in data:
            for tech in data["technologies"]:
                tech_lower = tech.lower()
                
                # Check which category the technology belongs to
                for category, keywords in self.tech_keywords.items():
                    if tech_lower in keywords and tech_lower not in technologies[category]:
                        technologies[category].append(tech_lower)
        
        # Extract from tags
        if "tags" in data:
            for tag in data["tags"]:
                tag_lower = tag.lower()
                
                # Check which category the tag belongs to
                for category, keywords in self.tech_keywords.items():
                    if tag_lower in keywords and tag_lower not in technologies[category]:
                        technologies[category].append(tag_lower)
        
        # Extract from description
        if "description" in data:
            description = data["description"].lower()
            self._extract_technologies_from_text(description, technologies)
        
        return technologies
    
    def _extract_technologies_from_text(self, text: str, technologies: Dict[str, List[str]]) -> None:
        """
        Extract technologies from text.
        
        Args:
            text: Text to process
            technologies: Dictionary to update with extracted technologies
        """
        text_lower = text.lower()
        
        # Check for each category of technology
        for category, keywords in self.tech_keywords.items():
            for keyword in keywords:
                # Use word boundaries to match whole words
                pattern = r'\b' + re.escape(keyword) + r'\b'
                if re.search(pattern, text_lower) and keyword not in technologies[category]:
                    technologies[category].append(keyword)
    
    def _extract_technologies_from_topics(self, topics: List[str], technologies: Dict[str, Dict[str, int]]) -> None:
        """
        Extract technologies from repository topics.
        
        Args:
            topics: List of topics
            technologies: Dictionary to update with extracted technologies
        """
        for topic in topics:
            topic_lower = topic.lower()
            
            # Check which category the topic belongs to
            for category, keywords in self.tech_keywords.items():
                if topic_lower in keywords:
                    if topic_lower in technologies[category]:
                        technologies[category][topic_lower] += 1
                    else:
                        technologies[category][topic_lower] = 1
    
    def _extract_organizations(self, data: Dict[str, Any]) -> List[str]:
        """
        Extract organizations from data.
        
        Args:
            data: Data to process
            
        Returns:
            Extracted organizations
        """
        organizations = []
        
        # Extract from author field
        if "author" in data:
            author = data["author"]
            # Check if author might be an organization (contains specific keywords)
            org_indicators = ["team", "group", "inc", "llc", "ltd", "company", "org", "foundation"]
            if any(indicator in author.lower() for indicator in org_indicators):
                organizations.append(author)
        
        # Extract from description
        if "description" in data:
            description = data["description"]
            # Extract potential organizations (capitalized words followed by org indicators)
            org_pattern = r'\b([A-Z][a-zA-Z]+ (?:Team|Group|Inc|LLC|Ltd|Company|Organization|Foundation))\b'
            for match in re.finditer(org_pattern, description):
                org = match.group(1)
                if org not in organizations:
                    organizations.append(org)
        
        return organizations
    
    def _extract_products(self, data: Dict[str, Any]) -> List[str]:
        """
        Extract products from data.
        
        Args:
            data: Data to process
            
        Returns:
            Extracted products
        """
        products = []
        
        # Extract from name field (assuming it might be a product name)
        if "name" in data:
            name = data["name"]
            # Only consider as product if it has MCP-related terms
            if re.search(r'\b(MCP|protocol|server|client|SDK|API)\b', name, re.IGNORECASE):
                products.append(name)
        
        # Extract from tags
        if "tags" in data:
            product_indicators = ["tool", "sdk", "api", "client", "server", "framework", "library"]
            for tag in data["tags"]:
                if any(indicator in tag.lower() for indicator in product_indicators):
                    products.append(tag)
        
        return products
    
    def _extract_people(self, data: Dict[str, Any]) -> List[str]:
        """
        Extract people from data.
        
        Args:
            data: Data to process
            
        Returns:
            Extracted people
        """
        people = []
        
        # Extract from author field
        if "author" in data:
            author = data["author"]
            # Check if author might be a person (not an organization)
            org_indicators = ["team", "group", "inc", "llc", "ltd", "company", "org", "foundation"]
            if not any(indicator in author.lower() for indicator in org_indicators):
                people.append(author)
        
        return people
    
    def _extract_orgs_and_products_from_text(self, text: str) -> Dict[str, List[str]]:
        """
        Extract organizations and products from text.
        
        Args:
            text: Text to process
            
        Returns:
            Dictionary with extracted organizations and products
        """
        result = {
            "organizations": [],
            "products": []
        }
        
        # Extract potential organizations (capitalized words followed by org indicators)
        org_pattern = r'\b([A-Z][a-zA-Z]+ (?:Team|Group|Inc|LLC|Ltd|Company|Organization|Foundation))\b'
        for match in re.finditer(org_pattern, text):
            org = match.group(1)
            if org not in result["organizations"]:
                result["organizations"].append(org)
        
        # Extract potential products (capitalized words followed by product indicators)
        product_pattern = r'\b([A-Z][a-zA-Z]+ (?:API|SDK|Framework|Library|Tool|Client|Server))\b'
        for match in re.finditer(product_pattern, text):
            product = match.group(1)
            if product not in result["products"]:
                result["products"].append(product)
        
        return result
