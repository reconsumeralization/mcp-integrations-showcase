#!/usr/bin/env python3
"""
FeatureEngineer Module for MCP Market Intelligence

This module provides functionality to engineer features from entity data
for use in analysis and visualization.
"""

import os
import json
import logging
import numpy as np
from datetime import datetime
from typing import Dict, List, Any, Optional, Union, Set

from mcptools.market_intel.processors.base import BaseProcessor

class FeatureEngineer(BaseProcessor):
    """
    Processor for engineering features from data
    
    This class creates numerical features and metrics from entity data
    to enable more advanced analysis and visualization.
    """
    
    def __init__(self, output_dir: str, verbose: bool = False, **kwargs):
        """
        Initialize the feature engineer.
        
        Args:
            output_dir: Directory to save processed data
            verbose: Enable verbose logging
            **kwargs: Additional parameters specific to this processor
        """
        super().__init__(output_dir, verbose)
        
    def process(self, input_filepath: str) -> str:
        """
        Engineer features from entity data.
        
        Args:
            input_filepath: Path to the input file
            
        Returns:
            Path to the processed data file
        """
        self.logger.info(f"Engineering features from {input_filepath}")
        
        # Load input data
        input_data = self.load_data(input_filepath)
        input_metadata = self.extract_input_metadata(input_data)
        
        # Extract actual data
        data = input_data.get("data", {})
        
        # Engineer features based on the data structure
        engineered_data = self._engineer_features(data)
        
        # Create output file name based on input
        input_filename = os.path.basename(input_filepath)
        output_filename = f"features_{input_filename}"
        
        # Save the processed data
        output_filepath = self.save_data(engineered_data, output_filename, input_metadata)
        
        self.logger.info(f"Features engineered and saved to {output_filepath}")
        
        return output_filepath
    
    def _engineer_features(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Engineer features from the data based on its structure.
        
        Args:
            data: Data to process
            
        Returns:
            Processed data with engineered features
        """
        # Copy the data to avoid modifying the original
        engineered = data.copy()
        
        # Engineer features based on the data structure
        if "servers" in engineered:
            engineered["servers"] = self._engineer_server_features(engineered["servers"])
            engineered["features"] = self._compute_ecosystem_features(engineered["servers"], engineered.get("entities", {}))
        elif "tools" in engineered:
            engineered["tools"] = self._engineer_tool_features(engineered["tools"])
            engineered["features"] = self._compute_tools_features(engineered["tools"], engineered.get("entities", {}))
        elif "github" in engineered or "twitter" in engineered or "hackernews" in engineered:
            engineered["features"] = self._compute_realtime_features(engineered)
        
        # Add engineering timestamp
        engineered["engineering_timestamp"] = datetime.now().isoformat()
        
        return engineered
    
    def _engineer_server_features(self, servers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Engineer features for server data.
        
        Args:
            servers: List of server data
            
        Returns:
            Server data with engineered features
        """
        engineered_servers = []
        
        for server in servers:
            # Create a copy of the server
            engineered_server = server.copy()
            
            # Calculate basic features
            features = {}
            
            # Text length features
            features["name_length"] = len(server.get("name", ""))
            features["description_length"] = len(server.get("description", ""))
            
            # Count features
            features["tag_count"] = len(server.get("tags", []))
            features["technology_count"] = len(server.get("technologies", []))
            
            # Entity features
            if "entities" in server:
                entities = server["entities"]
                tech_count = sum(len(techs) for techs in entities.get("technologies", {}).values())
                features["entity_technology_count"] = tech_count
                features["entity_organization_count"] = len(entities.get("organizations", []))
                features["entity_product_count"] = len(entities.get("products", []))
                features["entity_people_count"] = len(entities.get("people", []))
            
            # Domain features
            features["has_mcp_tag"] = 1 if "mcp" in [tag.lower() for tag in server.get("tags", [])] else 0
            features["has_ai_tag"] = 1 if "ai" in [tag.lower() for tag in server.get("tags", [])] else 0
            features["is_production"] = 1 if "production" in [tag.lower() for tag in server.get("tags", [])] else 0
            
            # Date features if available
            if "added_at" in server:
                try:
                    added_date = datetime.fromisoformat(server["added_at"].replace("Z", "+00:00"))
                    now = datetime.now()
                    features["days_since_added"] = (now - added_date).days
                except (ValueError, TypeError):
                    features["days_since_added"] = 0
            
            # Add features to the server
            engineered_server["features"] = features
            
            engineered_servers.append(engineered_server)
        
        return engineered_servers
    
    def _compute_ecosystem_features(self, servers: List[Dict[str, Any]], entities: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute ecosystem-wide features from server data.
        
        Args:
            servers: List of server data with engineered features
            entities: Aggregated entity data
            
        Returns:
            Ecosystem-wide features
        """
        features = {}
        
        # Basic count statistics
        features["total_servers"] = len(servers)
        
        # Extract all tags and technologies
        all_tags = []
        all_technologies = []
        
        for server in servers:
            all_tags.extend(server.get("tags", []))
            all_technologies.extend(server.get("technologies", []))
        
        # Count unique tags and technologies
        features["unique_tag_count"] = len(set(all_tags))
        features["unique_technology_count"] = len(set(all_technologies))
        
        # Author statistics
        authors = [server.get("author", "") for server in servers]
        author_counts = {}
        
        for author in authors:
            if author in author_counts:
                author_counts[author] += 1
            else:
                author_counts[author] = 1
        
        features["unique_author_count"] = len(author_counts)
        features["max_servers_per_author"] = max(author_counts.values()) if author_counts else 0
        
        # Technology adoption metrics
        if all_technologies:
            tech_counts = {}
            for tech in all_technologies:
                if tech in tech_counts:
                    tech_counts[tech] += 1
                else:
                    tech_counts[tech] = 1
            
            features["top_technology"] = max(tech_counts.items(), key=lambda x: x[1])[0]
            features["top_technology_adoption_rate"] = max(tech_counts.values()) / features["total_servers"]
        
        # Feature statistics from server features
        if servers and "features" in servers[0]:
            # Calculate average feature values
            feature_names = servers[0]["features"].keys()
            for feature_name in feature_names:
                values = [server["features"].get(feature_name, 0) for server in servers]
                features[f"avg_{feature_name}"] = sum(values) / len(values) if values else 0
        
        # Entity-based features
        if entities:
            # Technology diversity score (number of unique technologies across all categories)
            tech_diversity = 0
            for tech_type, techs in entities.get("technologies", {}).items():
                tech_diversity += len(techs)
            
            features["technology_diversity_score"] = tech_diversity
            
            # Organization count
            features["organization_count"] = len(entities.get("organizations", {}))
            
            # Product count
            features["product_count"] = len(entities.get("products", {}))
            
            # People count
            features["people_count"] = len(entities.get("people", {}))
        
        return features
    
    def _engineer_tool_features(self, tools: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Engineer features for tool data.
        
        Args:
            tools: List of tool data
            
        Returns:
            Tool data with engineered features
        """
        engineered_tools = []
        
        for tool in tools:
            # Create a copy of the tool
            engineered_tool = tool.copy()
            
            # Calculate basic features
            features = {}
            
            # Text length features
            features["name_length"] = len(tool.get("name", ""))
            features["description_length"] = len(tool.get("description", ""))
            features["tagline_length"] = len(tool.get("tagline", ""))
            
            # Count features
            features["topic_count"] = len(tool.get("topics", []))
            
            # Popularity features
            features["votes_count"] = tool.get("votes_count", 0)
            features["comments_count"] = tool.get("comments_count", 0)
            
            # Entity features
            if "entities" in tool:
                entities = tool["entities"]
                tech_count = sum(len(techs) for techs in entities.get("technologies", {}).values())
                features["entity_technology_count"] = tech_count
                features["entity_organization_count"] = len(entities.get("organizations", []))
                features["entity_product_count"] = len(entities.get("products", []))
                features["entity_people_count"] = len(entities.get("people", []))
            
            # Domain features
            features["has_ai_topic"] = 1 if "ai" in [topic.lower() for topic in tool.get("topics", [])] else 0
            features["has_mcp_topic"] = 1 if "mcp" in [topic.lower() for topic in tool.get("topics", [])] else 0
            
            # Date features if available
            if "created_at" in tool:
                try:
                    created_date = datetime.fromisoformat(tool["created_at"].replace("Z", "+00:00"))
                    now = datetime.now()
                    features["days_since_created"] = (now - created_date).days
                except (ValueError, TypeError):
                    features["days_since_created"] = 0
            
            # Add features to the tool
            engineered_tool["features"] = features
            
            engineered_tools.append(engineered_tool)
        
        return engineered_tools
    
    def _compute_tools_features(self, tools: List[Dict[str, Any]], entities: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute tool-wide features from tool data.
        
        Args:
            tools: List of tool data with engineered features
            entities: Aggregated entity data
            
        Returns:
            Tool-wide features
        """
        features = {}
        
        # Basic count statistics
        features["total_tools"] = len(tools)
        
        # Extract all topics
        all_topics = []
        
        for tool in tools:
            all_topics.extend(tool.get("topics", []))
        
        # Count unique topics
        features["unique_topic_count"] = len(set(all_topics))
        
        # Popularity statistics
        votes_counts = [tool.get("votes_count", 0) for tool in tools]
        comments_counts = [tool.get("comments_count", 0) for tool in tools]
        
        features["total_votes"] = sum(votes_counts)
        features["avg_votes_per_tool"] = sum(votes_counts) / len(tools) if tools else 0
        features["max_votes"] = max(votes_counts) if votes_counts else 0
        
        features["total_comments"] = sum(comments_counts)
        features["avg_comments_per_tool"] = sum(comments_counts) / len(tools) if tools else 0
        features["max_comments"] = max(comments_counts) if comments_counts else 0
        
        # Topic adoption metrics
        if all_topics:
            topic_counts = {}
            for topic in all_topics:
                if topic in topic_counts:
                    topic_counts[topic] += 1
                else:
                    topic_counts[topic] = 1
            
            features["top_topic"] = max(topic_counts.items(), key=lambda x: x[1])[0]
            features["top_topic_adoption_rate"] = max(topic_counts.values()) / features["total_tools"]
        
        # Feature statistics from tool features
        if tools and "features" in tools[0]:
            # Calculate average feature values
            feature_names = tools[0]["features"].keys()
            for feature_name in feature_names:
                values = [tool["features"].get(feature_name, 0) for tool in tools]
                features[f"avg_{feature_name}"] = sum(values) / len(values) if values else 0
        
        # Entity-based features
        if entities:
            # Technology diversity score (number of unique technologies across all categories)
            tech_diversity = 0
            for tech_type, techs in entities.get("technologies", {}).items():
                tech_diversity += len(techs)
            
            features["technology_diversity_score"] = tech_diversity
            
            # Organization count
            features["organization_count"] = len(entities.get("organizations", {}))
            
            # Product count
            features["product_count"] = len(entities.get("products", {}))
            
            # People count
            features["people_count"] = len(entities.get("people", {}))
        
        return features
    
    def _compute_realtime_features(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute features from real-time data.
        
        Args:
            data: Real-time data
            
        Returns:
            Real-time features
        """
        features = {
            "github_features": {},
            "twitter_features": {},
            "hackernews_features": {}
        }
        
        # GitHub features
        if "github" in data:
            github_data = data["github"]
            github_features = {}
            
            # Repository counts
            github_features["total_repositories"] = len(github_data.get("repositories", []))
            
            # Stars and forks
            all_stars = [repo.get("stars", 0) for repo in github_data.get("repositories", [])]
            all_forks = [repo.get("forks", 0) for repo in github_data.get("repositories", [])]
            
            github_features["total_stars"] = sum(all_stars)
            github_features["avg_stars_per_repo"] = sum(all_stars) / github_features["total_repositories"] if github_features["total_repositories"] > 0 else 0
            github_features["max_stars"] = max(all_stars) if all_stars else 0
            
            github_features["total_forks"] = sum(all_forks)
            github_features["avg_forks_per_repo"] = sum(all_forks) / github_features["total_repositories"] if github_features["total_repositories"] > 0 else 0
            github_features["max_forks"] = max(all_forks) if all_forks else 0
            
            # Language distribution
            languages = [repo.get("language", "Unknown") for repo in github_data.get("repositories", [])]
            lang_counts = {}
            
            for lang in languages:
                if lang in lang_counts:
                    lang_counts[lang] += 1
                else:
                    lang_counts[lang] = 1
            
            github_features["unique_language_count"] = len(lang_counts)
            github_features["top_language"] = max(lang_counts.items(), key=lambda x: x[1])[0] if lang_counts else "Unknown"
            
            # Issue and commit counts
            github_features["total_issues"] = len(github_data.get("issues", []))
            github_features["total_commits"] = len(github_data.get("commits", []))
            
            features["github_features"] = github_features
        
        # Twitter features
        if "twitter" in data:
            twitter_data = data["twitter"]
            twitter_features = {}
            
            # Tweet counts
            twitter_features["total_tweets"] = len(twitter_data.get("tweets", []))
            
            # Engagement metrics
            all_retweets = [tweet.get("retweets", 0) for tweet in twitter_data.get("tweets", [])]
            all_likes = [tweet.get("likes", 0) for tweet in twitter_data.get("tweets", [])]
            
            twitter_features["total_retweets"] = sum(all_retweets)
            twitter_features["avg_retweets_per_tweet"] = sum(all_retweets) / twitter_features["total_tweets"] if twitter_features["total_tweets"] > 0 else 0
            
            twitter_features["total_likes"] = sum(all_likes)
            twitter_features["avg_likes_per_tweet"] = sum(all_likes) / twitter_features["total_tweets"] if twitter_features["total_tweets"] > 0 else 0
            
            # User counts
            twitter_features["unique_users"] = len(twitter_data.get("users", []))
            
            features["twitter_features"] = twitter_features
        
        # Hacker News features
        if "hackernews" in data:
            hn_data = data["hackernews"]
            hn_features = {}
            
            # Story counts
            hn_features["total_stories"] = len(hn_data.get("stories", []))
            
            # Points and comments
            all_points = [story.get("points", 0) for story in hn_data.get("stories", [])]
            all_comments = [story.get("num_comments", 0) for story in hn_data.get("stories", [])]
            
            hn_features["total_points"] = sum(all_points)
            hn_features["avg_points_per_story"] = sum(all_points) / hn_features["total_stories"] if hn_features["total_stories"] > 0 else 0
            hn_features["max_points"] = max(all_points) if all_points else 0
            
            hn_features["total_comments"] = sum(all_comments)
            hn_features["avg_comments_per_story"] = sum(all_comments) / hn_features["total_stories"] if hn_features["total_stories"] > 0 else 0
            hn_features["max_comments"] = max(all_comments) if all_comments else 0
            
            # Author metrics
            authors = [story.get("author", "") for story in hn_data.get("stories", [])]
            author_counts = {}
            
            for author in authors:
                if author in author_counts:
                    author_counts[author] += 1
                else:
                    author_counts[author] = 1
            
            hn_features["unique_author_count"] = len(author_counts)
            
            features["hackernews_features"] = hn_features
        
        # Compute cross-platform features if multiple platforms are available
        platform_count = sum(1 for platform in ["github_features", "twitter_features", "hackernews_features"] if features[platform])
        if platform_count > 1:
            cross_platform = {}
            
            # Total items across platforms
            total_items = 0
            if "github_features" in features and features["github_features"]:
                total_items += features["github_features"].get("total_repositories", 0)
            if "twitter_features" in features and features["twitter_features"]:
                total_items += features["twitter_features"].get("total_tweets", 0)
            if "hackernews_features" in features and features["hackernews_features"]:
                total_items += features["hackernews_features"].get("total_stories", 0)
            
            cross_platform["total_items"] = total_items
            
            # Platform distribution
            platform_distribution = {}
            if "github_features" in features and features["github_features"]:
                platform_distribution["github"] = features["github_features"].get("total_repositories", 0) / total_items if total_items > 0 else 0
            if "twitter_features" in features and features["twitter_features"]:
                platform_distribution["twitter"] = features["twitter_features"].get("total_tweets", 0) / total_items if total_items > 0 else 0
            if "hackernews_features" in features and features["hackernews_features"]:
                platform_distribution["hackernews"] = features["hackernews_features"].get("total_stories", 0) / total_items if total_items > 0 else 0
            
            cross_platform["platform_distribution"] = platform_distribution
            
            features["cross_platform_features"] = cross_platform
        
        return features
