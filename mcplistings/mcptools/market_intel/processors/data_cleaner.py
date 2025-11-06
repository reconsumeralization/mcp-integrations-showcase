#!/usr/bin/env python3
"""
DataCleaner Module for MCP Market Intelligence

This module provides functionality to clean raw data by removing duplicates,
handling missing values, and standardizing formats.
"""

import os
import json
import logging
import re
from datetime import datetime
from typing import Dict, List, Any, Optional, Union

from mcptools.market_intel.processors.base import BaseProcessor

class DataCleaner(BaseProcessor):
    """
    Processor for cleaning raw data
    
    This class cleans raw data by removing duplicates, handling missing values,
    and standardizing formats for further processing.
    """
    
    def __init__(self, output_dir: str, verbose: bool = False, **kwargs):
        """
        Initialize the data cleaner.
        
        Args:
            output_dir: Directory to save cleaned data
            verbose: Enable verbose logging
            **kwargs: Additional parameters specific to this processor
        """
        super().__init__(output_dir, verbose)
        self.standardize_dates = kwargs.get("standardize_dates", True)
        self.remove_duplicates = kwargs.get("remove_duplicates", True)
        self.fill_missing = kwargs.get("fill_missing", True)
        
    def process(self, input_filepath: str) -> str:
        """
        Clean raw data from an input file.
        
        Args:
            input_filepath: Path to the input file
            
        Returns:
            Path to the cleaned data file
        """
        self.logger.info(f"Cleaning data from {input_filepath}")
        
        # Load input data
        input_data = self.load_data(input_filepath)
        input_metadata = self.extract_input_metadata(input_data)
        
        # Extract actual data
        data = input_data.get("data", {})
        
        # Clean the data based on its structure
        cleaned_data = self._clean_data(data)
        
        # Create output file name
        input_filename = os.path.basename(input_filepath)
        output_filename = f"cleaned_{input_filename}"
        
        # Save cleaned data
        output_filepath = self.save_data(cleaned_data, output_filename, input_metadata)
        
        self.logger.info(f"Data cleaned and saved to {output_filepath}")
        
        return output_filepath
    
    def _clean_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Clean the data based on its structure.
        
        Args:
            data: Data to clean
            
        Returns:
            Cleaned data
        """
        # Copy the data to avoid modifying the original
        cleaned = data.copy()
        
        # Handle different data structures
        if "servers" in cleaned:
            cleaned["servers"] = self._clean_servers(cleaned["servers"])
            cleaned["count"] = len(cleaned["servers"])
        elif "tools" in cleaned:
            cleaned["tools"] = self._clean_tools(cleaned["tools"])
            cleaned["count"] = len(cleaned["tools"])
        elif "github" in cleaned or "twitter" in cleaned or "hackernews" in cleaned:
            # Clean real-time data
            if "github" in cleaned:
                cleaned["github"] = self._clean_github_data(cleaned["github"])
            if "twitter" in cleaned:
                cleaned["twitter"] = self._clean_twitter_data(cleaned["twitter"])
            if "hackernews" in cleaned:
                cleaned["hackernews"] = self._clean_hackernews_data(cleaned["hackernews"])
        
        # Add cleaning timestamp
        cleaned["cleaning_timestamp"] = datetime.now().isoformat()
        
        return cleaned
    
    def _clean_servers(self, servers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Clean server data.
        
        Args:
            servers: List of server data
            
        Returns:
            Cleaned server data
        """
        cleaned_servers = []
        seen_urls = set()
        
        for server in servers:
            # Skip duplicates if enabled
            if self.remove_duplicates and server.get("url") in seen_urls:
                continue
            
            # Track seen URLs
            if server.get("url"):
                seen_urls.add(server.get("url"))
            
            # Create a cleaned copy
            cleaned_server = server.copy()
            
            # Standardize dates
            if self.standardize_dates and "added_at" in cleaned_server:
                cleaned_server["added_at"] = self._standardize_date(cleaned_server["added_at"])
            
            # Fill missing values
            if self.fill_missing:
                cleaned_server["description"] = cleaned_server.get("description") or "No description provided"
                cleaned_server["author"] = cleaned_server.get("author") or "Unknown"
                cleaned_server["tags"] = cleaned_server.get("tags") or []
                cleaned_server["technologies"] = cleaned_server.get("technologies") or []
            
            # Clean text fields
            if "description" in cleaned_server:
                cleaned_server["description"] = self._clean_text(cleaned_server["description"])
            
            # Add to cleaned servers
            cleaned_servers.append(cleaned_server)
        
        return cleaned_servers
    
    def _clean_tools(self, tools: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Clean tool data.
        
        Args:
            tools: List of tool data
            
        Returns:
            Cleaned tool data
        """
        cleaned_tools = []
        seen_ids = set()
        
        for tool in tools:
            # Skip duplicates if enabled
            if self.remove_duplicates and tool.get("id") in seen_ids:
                continue
            
            # Track seen IDs
            if tool.get("id"):
                seen_ids.add(tool.get("id"))
            
            # Create a cleaned copy
            cleaned_tool = tool.copy()
            
            # Standardize dates
            if self.standardize_dates and "created_at" in cleaned_tool:
                cleaned_tool["created_at"] = self._standardize_date(cleaned_tool["created_at"])
            
            # Fill missing values
            if self.fill_missing:
                cleaned_tool["description"] = cleaned_tool.get("description") or "No description provided"
                cleaned_tool["tagline"] = cleaned_tool.get("tagline") or "No tagline provided"
                cleaned_tool["topics"] = cleaned_tool.get("topics") or []
            
            # Clean text fields
            if "description" in cleaned_tool:
                cleaned_tool["description"] = self._clean_text(cleaned_tool["description"])
            if "tagline" in cleaned_tool:
                cleaned_tool["tagline"] = self._clean_text(cleaned_tool["tagline"])
            
            # Add to cleaned tools
            cleaned_tools.append(cleaned_tool)
        
        return cleaned_tools
    
    def _clean_github_data(self, github_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Clean GitHub data.
        
        Args:
            github_data: GitHub data
            
        Returns:
            Cleaned GitHub data
        """
        cleaned_data = github_data.copy()
        
        # Clean repositories
        if "repositories" in cleaned_data:
            cleaned_repos = []
            seen_ids = set()
            
            for repo in cleaned_data["repositories"]:
                # Skip duplicates
                if self.remove_duplicates and repo.get("id") in seen_ids:
                    continue
                
                # Track seen IDs
                if repo.get("id"):
                    seen_ids.add(repo.get("id"))
                
                # Clean the repository
                cleaned_repo = repo.copy()
                
                # Standardize dates
                if self.standardize_dates and "updated_at" in cleaned_repo:
                    cleaned_repo["updated_at"] = self._standardize_date(cleaned_repo["updated_at"])
                
                # Fill missing values
                if self.fill_missing:
                    cleaned_repo["description"] = cleaned_repo.get("description") or "No description provided"
                    cleaned_repo["language"] = cleaned_repo.get("language") or "Unknown"
                    cleaned_repo["topics"] = cleaned_repo.get("topics") or []
                
                # Clean text fields
                if "description" in cleaned_repo:
                    cleaned_repo["description"] = self._clean_text(cleaned_repo["description"])
                
                cleaned_repos.append(cleaned_repo)
            
            cleaned_data["repositories"] = cleaned_repos
            cleaned_data["total_repos"] = len(cleaned_repos)
        
        # Similarly clean issues and commits if needed
        
        return cleaned_data
    
    def _clean_twitter_data(self, twitter_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Clean Twitter data.
        
        Args:
            twitter_data: Twitter data
            
        Returns:
            Cleaned Twitter data
        """
        cleaned_data = twitter_data.copy()
        
        # Clean tweets if present
        if "tweets" in cleaned_data:
            cleaned_tweets = []
            seen_ids = set()
            
            for tweet in cleaned_data["tweets"]:
                # Skip duplicates
                if self.remove_duplicates and tweet.get("id") in seen_ids:
                    continue
                
                # Track seen IDs
                if tweet.get("id"):
                    seen_ids.add(tweet.get("id"))
                
                # Clean the tweet
                cleaned_tweet = tweet.copy()
                
                # Standardize dates
                if self.standardize_dates and "created_at" in cleaned_tweet:
                    cleaned_tweet["created_at"] = self._standardize_date(cleaned_tweet["created_at"])
                
                # Clean text fields
                if "text" in cleaned_tweet:
                    cleaned_tweet["text"] = self._clean_text(cleaned_tweet["text"])
                
                cleaned_tweets.append(cleaned_tweet)
            
            cleaned_data["tweets"] = cleaned_tweets
            cleaned_data["total_tweets"] = len(cleaned_tweets)
        
        return cleaned_data
    
    def _clean_hackernews_data(self, hackernews_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Clean Hacker News data.
        
        Args:
            hackernews_data: Hacker News data
            
        Returns:
            Cleaned Hacker News data
        """
        cleaned_data = hackernews_data.copy()
        
        # Clean stories if present
        if "stories" in cleaned_data:
            cleaned_stories = []
            seen_ids = set()
            
            for story in cleaned_data["stories"]:
                # Skip duplicates
                if self.remove_duplicates and story.get("id") in seen_ids:
                    continue
                
                # Track seen IDs
                if story.get("id"):
                    seen_ids.add(story.get("id"))
                
                # Clean the story
                cleaned_story = story.copy()
                
                # Standardize dates
                if self.standardize_dates and "created_at" in cleaned_story:
                    cleaned_story["created_at"] = self._standardize_date(cleaned_story["created_at"])
                
                # Clean text fields
                if "title" in cleaned_story:
                    cleaned_story["title"] = self._clean_text(cleaned_story["title"])
                
                cleaned_stories.append(cleaned_story)
            
            cleaned_data["stories"] = cleaned_stories
            cleaned_data["total_stories"] = len(cleaned_stories)
        
        # Similarly clean comments if needed
        
        return cleaned_data
    
    def _standardize_date(self, date_str: str) -> str:
        """
        Standardize a date string to ISO format.
        
        Args:
            date_str: Date string
            
        Returns:
            Standardized date string
        """
        if not date_str:
            return ""
        
        try:
            # Try parsing common date formats
            for fmt in [
                "%Y-%m-%dT%H:%M:%S.%fZ",  # ISO format with milliseconds
                "%Y-%m-%dT%H:%M:%SZ",     # ISO format without milliseconds
                "%Y-%m-%d %H:%M:%S",      # Standard datetime format
                "%Y-%m-%d",               # Just date
                "%b %d, %Y",              # e.g., "Apr 29, 2025"
                "%d %b %Y",               # e.g., "29 Apr 2025"
                "%B %d, %Y",              # e.g., "April 29, 2025"
            ]:
                try:
                    dt = datetime.strptime(date_str, fmt)
                    return dt.isoformat()
                except ValueError:
                    continue
            
            # If we couldn't parse the date, return as is
            return date_str
        except Exception as e:
            self.logger.warning(f"Error standardizing date {date_str}: {e}")
            return date_str
    
    def _clean_text(self, text: str) -> str:
        """
        Clean text by removing extra whitespace, HTML tags, etc.
        
        Args:
            text: Text to clean
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Convert to string if it's not already
        if not isinstance(text, str):
            text = str(text)
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text
