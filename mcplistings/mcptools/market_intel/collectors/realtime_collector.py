#!/usr/bin/env python3
"""
RealTimeDataCollector Module for MCP Market Intelligence

This module provides functionality to collect real-time data from GitHub,
Twitter, and Hacker News related to MCP and AI technologies.
"""

import os
import json
import logging
import requests
import time
from datetime import datetime
from typing import Dict, List, Any, Optional, Union
from bs4 import BeautifulSoup

from mcptools.market_intel.collectors.base import BaseCollector

class RealTimeDataCollector(BaseCollector):
    """
    Collector for real-time data from GitHub, Twitter, and Hacker News
    
    This class collects data from various real-time sources to provide
    insights into current discussions, development activity, and trends
    related to MCP and AI technologies.
    """
    
    def __init__(self, output_dir: str, verbose: bool = False, 
                 github_token: Optional[str] = None, 
                 twitter_api_key: Optional[str] = None, **kwargs):
        """
        Initialize the real-time data collector.
        
        Args:
            output_dir: Directory to save collected data
            verbose: Enable verbose logging
            github_token: GitHub API token (optional)
            twitter_api_key: Twitter API key (optional)
            **kwargs: Additional parameters specific to this collector
        """
        super().__init__(output_dir, verbose)
        self.github_token = github_token
        self.twitter_api_key = twitter_api_key
        self.default_query = kwargs.get("default_query", "mcp protocol")
        self.github_api_url = "https://api.github.com"
        self.hn_api_url = "https://hacker-news.firebaseio.com/v0"
        self.hn_search_url = "https://hn.algolia.com/api/v1/search"
        
    def collect(self) -> str:
        """
        Collect real-time data from multiple sources.
        
        Returns:
            Path to the saved data file
        """
        self.logger.info("Collecting real-time data from GitHub, Twitter, and Hacker News")
        
        # Collect data from all sources
        github_data = self.collect_github_data(self.default_query)
        twitter_data = self.collect_twitter_data(self.default_query)
        hn_data = self.collect_hackernews_data(self.default_query)
        
        # Combine all data
        all_data = {
            "timestamp": datetime.now().isoformat(),
            "query": self.default_query,
            "github": github_data,
            "twitter": twitter_data,
            "hackernews": hn_data
        }
        
        # Save combined data
        filename = "realtime_data.json"
        filepath = self.save_data(all_data, filename)
        
        self.logger.info(f"Real-time data collected and saved to {filepath}")
        
        # Save individual data files for specific analysis
        self.save_data(github_data, "github_activity.json")
        self.save_data(twitter_data, "twitter_mentions.json")
        self.save_data(hn_data, "hackernews_discussions.json")
        
        return filepath
    
    def collect_github_data(self, query: str, max_repos: int = 50) -> Dict[str, Any]:
        """
        Collect data from GitHub related to the query.
        
        Args:
            query: Search query
            max_repos: Maximum number of repositories to collect
            
        Returns:
            Dictionary containing GitHub data
        """
        self.logger.info(f"Collecting GitHub data for query: {query}")
        
        repos = []
        issues = []
        commits = []
        
        try:
            # Set up headers for GitHub API
            headers = {"Accept": "application/vnd.github.v3+json"}
            if self.github_token:
                headers["Authorization"] = f"token {self.github_token}"
            
            # Search for repositories
            repo_url = f"{self.github_api_url}/search/repositories"
            repo_params = {"q": query, "sort": "updated", "order": "desc", "per_page": max_repos}
            
            repo_response = requests.get(repo_url, headers=headers, params=repo_params)
            repo_response.raise_for_status()
            
            repo_data = repo_response.json()
            
            for repo_item in repo_data.get("items", []):
                repo_info = {
                    "id": repo_item.get("id"),
                    "name": repo_item.get("name"),
                    "full_name": repo_item.get("full_name"),
                    "description": repo_item.get("description"),
                    "url": repo_item.get("html_url"),
                    "stars": repo_item.get("stargazers_count"),
                    "forks": repo_item.get("forks_count"),
                    "language": repo_item.get("language"),
                    "topics": repo_item.get("topics", []),
                    "updated_at": repo_item.get("updated_at")
                }
                repos.append(repo_info)
                
                # Rate limiting - avoid hitting GitHub API limits
                time.sleep(0.5)
                
                # Get recent issues for this repository
                if len(repos) <= 5:  # Only get issues for top 5 repos to avoid rate limiting
                    issues_url = f"{self.github_api_url}/repos/{repo_info['full_name']}/issues"
                    issues_params = {"sort": "updated", "direction": "desc", "per_page": 5}
                    
                    issues_response = requests.get(issues_url, headers=headers, params=issues_params)
                    if issues_response.status_code == 200:
                        for issue in issues_response.json():
                            issue_info = {
                                "id": issue.get("id"),
                                "title": issue.get("title"),
                                "url": issue.get("html_url"),
                                "created_at": issue.get("created_at"),
                                "updated_at": issue.get("updated_at"),
                                "repo": repo_info['full_name']
                            }
                            issues.append(issue_info)
                    
                    # Rate limiting
                    time.sleep(0.5)
                    
                    # Get recent commits for this repository
                    commits_url = f"{self.github_api_url}/repos/{repo_info['full_name']}/commits"
                    commits_params = {"per_page": 5}
                    
                    commits_response = requests.get(commits_url, headers=headers, params=commits_params)
                    if commits_response.status_code == 200:
                        for commit in commits_response.json():
                            if isinstance(commit, dict) and "sha" in commit:
                                commit_info = {
                                    "sha": commit.get("sha"),
                                    "url": commit.get("html_url"),
                                    "message": commit.get("commit", {}).get("message", ""),
                                    "author": commit.get("commit", {}).get("author", {}).get("name", ""),
                                    "date": commit.get("commit", {}).get("author", {}).get("date", ""),
                                    "repo": repo_info['full_name']
                                }
                                commits.append(commit_info)
                    
                    # Rate limiting
                    time.sleep(0.5)
            
            self.logger.info(f"Collected {len(repos)} repositories, {len(issues)} issues, and {len(commits)} commits from GitHub")
            
        except Exception as e:
            self.logger.error(f"Error collecting GitHub data: {e}")
        
        # Build the result structure
        github_data = {
            "query": query,
            "timestamp": datetime.now().isoformat(),
            "repositories": repos,
            "issues": issues,
            "commits": commits,
            "total_repos": len(repos),
            "total_issues": len(issues),
            "total_commits": len(commits)
        }
        
        return github_data
    
    def collect_twitter_data(self, query: str, max_tweets: int = 100) -> Dict[str, Any]:
        """
        Collect data from Twitter related to the query.
        
        Args:
            query: Search query
            max_tweets: Maximum number of tweets to collect
            
        Returns:
            Dictionary containing Twitter data
        """
        self.logger.info(f"Collecting Twitter data for query: {query}")
        
        tweets = []
        users = []
        
        try:
            if self.twitter_api_key:
                # Use Twitter API if key is provided
                # Implementation would depend on which Twitter API version you're using
                # This is placeholder code - you'd need to replace with actual Twitter API calls
                self.logger.warning("Twitter API implementation not complete - would require API credentials")
                
                # Placeholder for API response
                tweets = [{
                    "id": f"mock-{i}",
                    "text": f"This is a mock tweet about {query}",
                    "created_at": datetime.now().isoformat(),
                    "user": {
                        "id": f"user-{i}",
                        "username": f"user{i}",
                        "name": f"User {i}",
                        "followers_count": 100 + i
                    },
                    "retweets": i,
                    "likes": i * 2
                } for i in range(5)]
                
                users = [{
                    "id": f"user-{i}",
                    "username": f"user{i}",
                    "name": f"User {i}",
                    "followers_count": 100 + i,
                    "following_count": 50 + i,
                    "tweet_count": 1000 + i
                } for i in range(5)]
                
            else:
                # Fallback to web scraping if API key is not provided
                # Note: Web scraping Twitter is challenging and may violate ToS
                # This is a placeholder implementation
                self.logger.warning("Twitter web scraping not implemented - would require careful implementation")
                
                # Placeholder for scraped data
                tweets = [{
                    "id": f"mock-{i}",
                    "text": f"This is a mock tweet about {query}",
                    "created_at": datetime.now().isoformat(),
                    "user": {
                        "username": f"user{i}",
                        "name": f"User {i}"
                    }
                } for i in range(5)]
            
            self.logger.info(f"Collected {len(tweets)} tweets and {len(users)} users from Twitter")
            
        except Exception as e:
            self.logger.error(f"Error collecting Twitter data: {e}")
        
        # Build the result structure
        twitter_data = {
            "query": query,
            "timestamp": datetime.now().isoformat(),
            "tweets": tweets,
            "users": users,
            "total_tweets": len(tweets),
            "total_users": len(users),
            "note": "This data may be mock data if no API key was provided"
        }
        
        return twitter_data
    
    def collect_hackernews_data(self, query: str, max_items: int = 50) -> Dict[str, Any]:
        """
        Collect data from Hacker News related to the query.
        
        Args:
            query: Search query
            max_items: Maximum number of items to collect
            
        Returns:
            Dictionary containing Hacker News data
        """
        self.logger.info(f"Collecting Hacker News data for query: {query}")
        
        stories = []
        comments = []
        
        try:
            # Search for stories and comments using Algolia API
            search_url = f"{self.hn_search_url}"
            search_params = {"query": query, "tags": "story", "hitsPerPage": max_items}
            
            response = requests.get(search_url, params=search_params)
            response.raise_for_status()
            
            search_data = response.json()
            
            for hit in search_data.get("hits", []):
                story_info = {
                    "id": hit.get("objectID"),
                    "title": hit.get("title"),
                    "url": hit.get("url"),
                    "points": hit.get("points"),
                    "num_comments": hit.get("num_comments"),
                    "created_at": datetime.fromtimestamp(hit.get("created_at_i", 0)).isoformat(),
                    "author": hit.get("author")
                }
                stories.append(story_info)
                
                # Get comments for this story
                if story_info["num_comments"] > 0 and len(stories) <= 10:  # Only get comments for top 10 stories
                    comments_params = {"query": query, "tags": f"comment,story_{story_info['id']}", "hitsPerPage": 10}
                    
                    comments_response = requests.get(search_url, params=comments_params)
                    if comments_response.status_code == 200:
                        comments_data = comments_response.json()
                        
                        for comment_hit in comments_data.get("hits", []):
                            comment_info = {
                                "id": comment_hit.get("objectID"),
                                "text": comment_hit.get("comment_text"),
                                "created_at": datetime.fromtimestamp(comment_hit.get("created_at_i", 0)).isoformat(),
                                "author": comment_hit.get("author"),
                                "story_id": story_info["id"],
                                "story_title": story_info["title"]
                            }
                            comments.append(comment_info)
                    
                    # Rate limiting
                    time.sleep(0.5)
            
            self.logger.info(f"Collected {len(stories)} stories and {len(comments)} comments from Hacker News")
            
        except Exception as e:
            self.logger.error(f"Error collecting Hacker News data: {e}")
        
        # Build the result structure
        hn_data = {
            "query": query,
            "timestamp": datetime.now().isoformat(),
            "stories": stories,
            "comments": comments,
            "total_stories": len(stories),
            "total_comments": len(comments)
        }
        
        return hn_data
