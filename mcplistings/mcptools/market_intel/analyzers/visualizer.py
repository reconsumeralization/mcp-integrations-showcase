#!/usr/bin/env python3
"""
Visualizer Module for MCP Market Intelligence

This module provides functionality to create data visualizations for
insights generated from the MCP Market Intelligence Pipeline.
"""

import os
import json
import logging
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Union, Tuple

class Visualizer:
    """
    Creator of data visualizations
    
    This class generates visualizations from processed data to help
    identify patterns, trends, and insights in the MCP ecosystem.
    """
    
    def __init__(self, output_dir: str, verbose: bool = False, **kwargs):
        """
        Initialize the visualizer.
        
        Args:
            output_dir: Directory to save visualizations
            verbose: Enable verbose logging
            **kwargs: Additional parameters specific to this visualizer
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
        
        # Configure matplotlib
        plt.style.use('seaborn-v0_8-darkgrid')
        self.figsize = kwargs.get("figsize", (12, 8))
        self.dpi = kwargs.get("dpi", 150)
        
    def analyze(self, input_filepaths: List[str]) -> str:
        """
        Generate visualizations from input files.
        
        Args:
            input_filepaths: Paths to the input files
            
        Returns:
            Path to a directory containing the visualizations
        """
        self.logger.info(f"Generating visualizations from {len(input_filepaths)} input files")
        
        # Create a directory for this visualization run
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        viz_dir = os.path.join(self.output_dir, f"visualizations_{timestamp}")
        Path(viz_dir).mkdir(exist_ok=True, parents=True)
        
        # Load all input data
        data_by_type = self._load_and_categorize_data(input_filepaths)
        
        # Create visualizations based on the data we have
        created_files = []
        
        # Create MCP ecosystem visualizations
        if data_by_type.get("servers"):
            server_viz_files = self._create_server_visualizations(data_by_type["servers"], viz_dir)
            created_files.extend(server_viz_files)
        
        # Create Product Hunt visualizations
        if data_by_type.get("tools"):
            tool_viz_files = self._create_tool_visualizations(data_by_type["tools"], viz_dir)
            created_files.extend(tool_viz_files)
        
        # Create GitHub visualizations
        if data_by_type.get("github"):
            github_viz_files = self._create_github_visualizations(data_by_type["github"], viz_dir)
            created_files.extend(github_viz_files)
        
        # Create combined visualizations
        if len(data_by_type) > 1:
            combined_viz_files = self._create_combined_visualizations(data_by_type, viz_dir)
            created_files.extend(combined_viz_files)
        
        # Create a manifest file
        manifest_file = os.path.join(viz_dir, "manifest.json")
        manifest = {
            "generated_at": datetime.now().isoformat(),
            "input_files": input_filepaths,
            "output_files": created_files,
            "total_visualizations": len(created_files)
        }
        
        with open(manifest_file, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
            
        self.logger.info(f"Generated {len(created_files)} visualizations in {viz_dir}")
        
        return viz_dir
    
    def _load_and_categorize_data(self, filepaths: List[str]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Load and categorize data from input files.
        
        Args:
            filepaths: Paths to the input files
            
        Returns:
            Dictionary mapping data types to lists of data
        """
        data_by_type = {
            "servers": [],
            "tools": [],
            "github": [],
            "twitter": [],
            "hackernews": []
        }
        
        for filepath in filepaths:
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Extract actual data
                if "data" in data:
                    actual_data = data["data"]
                else:
                    actual_data = data
                
                # Categorize based on content
                if "servers" in actual_data:
                    data_by_type["servers"].append(actual_data)
                elif "tools" in actual_data:
                    data_by_type["tools"].append(actual_data)
                elif "github" in actual_data:
                    data_by_type["github"].append(actual_data["github"])
                elif "twitter" in actual_data:
                    data_by_type["twitter"].append(actual_data["twitter"])
                elif "hackernews" in actual_data:
                    data_by_type["hackernews"].append(actual_data["hackernews"])
                elif "repositories" in actual_data:
                    data_by_type["github"].append(actual_data)
                elif "tweets" in actual_data:
                    data_by_type["twitter"].append(actual_data)
                elif "stories" in actual_data:
                    data_by_type["hackernews"].append(actual_data)
                
            except Exception as e:
                self.logger.error(f"Error loading data from {filepath}: {e}")
        
        # Remove empty categories
        return {k: v for k, v in data_by_type.items() if v}
    
    def _create_server_visualizations(self, server_data_list: List[Dict[str, Any]], output_dir: str) -> List[str]:
        """
        Create visualizations for server data.
        
        Args:
            server_data_list: List of server data
            output_dir: Directory to save visualizations
            
        Returns:
            List of paths to created visualization files
        """
        created_files = []
        
        # Extract combined server list
        all_servers = []
        for data in server_data_list:
            if "servers" in data:
                all_servers.extend(data["servers"])
        
        if not all_servers:
            return created_files
        
        # 1. Server tags distribution
        tags_file = self._create_tag_distribution_chart(all_servers, output_dir, "server_tags_distribution.png")
        if tags_file:
            created_files.append(tags_file)
        
        # 2. Server technologies distribution
        tech_file = self._create_technology_distribution_chart(all_servers, output_dir, "server_technologies_distribution.png")
        if tech_file:
            created_files.append(tech_file)
        
        # 3. Server authors distribution
        authors_file = self._create_author_distribution_chart(all_servers, output_dir, "server_authors_distribution.png")
        if authors_file:
            created_files.append(authors_file)
        
        return created_files
    
    def _create_tool_visualizations(self, tool_data_list: List[Dict[str, Any]], output_dir: str) -> List[str]:
        """
        Create visualizations for tool data.
        
        Args:
            tool_data_list: List of tool data
            output_dir: Directory to save visualizations
            
        Returns:
            List of paths to created visualization files
        """
        created_files = []
        
        # Extract combined tool list
        all_tools = []
        for data in tool_data_list:
            if "tools" in data:
                all_tools.extend(data["tools"])
        
        if not all_tools:
            return created_files
        
        # 1. Tool topics distribution
        topics_file = self._create_topic_distribution_chart(all_tools, output_dir, "tool_topics_distribution.png")
        if topics_file:
            created_files.append(topics_file)
        
        # 2. Tool popularity (votes)
        votes_file = self._create_tool_popularity_chart(all_tools, output_dir, "tool_popularity.png")
        if votes_file:
            created_files.append(votes_file)
        
        return created_files
    
    def _create_github_visualizations(self, github_data_list: List[Dict[str, Any]], output_dir: str) -> List[str]:
        """
        Create visualizations for GitHub data.
        
        Args:
            github_data_list: List of GitHub data
            output_dir: Directory to save visualizations
            
        Returns:
            List of paths to created visualization files
        """
        created_files = []
        
        # Extract combined repository list
        all_repos = []
        for data in github_data_list:
            if "repositories" in data:
                all_repos.extend(data["repositories"])
        
        if not all_repos:
            return created_files
        
        # 1. Repository languages distribution
        languages_file = self._create_language_distribution_chart(all_repos, output_dir, "github_languages_distribution.png")
        if languages_file:
            created_files.append(languages_file)
        
        # 2. Repository popularity (stars)
        stars_file = self._create_repository_popularity_chart(all_repos, output_dir, "github_repository_popularity.png")
        if stars_file:
            created_files.append(stars_file)
        
        return created_files
    
    def _create_combined_visualizations(self, data_by_type: Dict[str, List[Dict[str, Any]]], output_dir: str) -> List[str]:
        """
        Create visualizations combining multiple data sources.
        
        Args:
            data_by_type: Dictionary mapping data types to lists of data
            output_dir: Directory to save visualizations
            
        Returns:
            List of paths to created visualization files
        """
        created_files = []
        
        # 1. Data source comparison
        source_file = self._create_data_source_comparison_chart(data_by_type, output_dir, "data_source_comparison.png")
        if source_file:
            created_files.append(source_file)
        
        return created_files
    
    def _create_tag_distribution_chart(self, servers: List[Dict[str, Any]], output_dir: str, filename: str) -> Optional[str]:
        """
        Create a chart showing the distribution of server tags.
        
        Args:
            servers: List of server data
            output_dir: Directory to save the chart
            filename: Name of the output file
            
        Returns:
            Path to the created file or None if creation failed
        """
        try:
            # Count tags
            tag_counts = {}
            for server in servers:
                for tag in server.get("tags", []):
                    if tag in tag_counts:
                        tag_counts[tag] += 1
                    else:
                        tag_counts[tag] = 1
            
            if not tag_counts:
                return None
            
            # Sort by count and take top 15
            top_tags = sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)[:15]
            
            # Create the chart
            plt.figure(figsize=self.figsize, dpi=self.dpi)
            
            tags = [tag for tag, _ in top_tags]
            counts = [count for _, count in top_tags]
            
            bars = plt.barh(tags, counts, color='skyblue')
            
            # Add count labels
            for bar in bars:
                width = bar.get_width()
                plt.text(width + 0.3, bar.get_y() + bar.get_height()/2, f"{width:.0f}", 
                         ha='left', va='center')
            
            plt.xlabel('Count')
            plt.title('Top Tags in MCP Servers')
            plt.tight_layout()
            
            # Save the figure
            output_path = os.path.join(output_dir, filename)
            plt.savefig(output_path)
            plt.close()
            
            self.logger.info(f"Created tag distribution chart: {output_path}")
            
            return output_path
        except Exception as e:
            self.logger.error(f"Error creating tag distribution chart: {e}")
            return None
    
    def _create_technology_distribution_chart(self, servers: List[Dict[str, Any]], output_dir: str, filename: str) -> Optional[str]:
        """
        Create a chart showing the distribution of server technologies.
        
        Args:
            servers: List of server data
            output_dir: Directory to save the chart
            filename: Name of the output file
            
        Returns:
            Path to the created file or None if creation failed
        """
        try:
            # Count technologies
            tech_counts = {}
            for server in servers:
                for tech in server.get("technologies", []):
                    if tech in tech_counts:
                        tech_counts[tech] += 1
                    else:
                        tech_counts[tech] = 1
            
            if not tech_counts:
                return None
            
            # Sort by count and take top 12
            top_techs = sorted(tech_counts.items(), key=lambda x: x[1], reverse=True)[:12]
            
            # Create the chart
            plt.figure(figsize=self.figsize, dpi=self.dpi)
            
            techs = [tech for tech, _ in top_techs]
            counts = [count for _, count in top_techs]
            
            # Create pie chart
            plt.pie(counts, labels=techs, autopct='%1.1f%%', startangle=90, shadow=True)
            plt.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle
            
            plt.title('Technology Distribution in MCP Servers')
            plt.tight_layout()
            
            # Save the figure
            output_path = os.path.join(output_dir, filename)
            plt.savefig(output_path)
            plt.close()
            
            self.logger.info(f"Created technology distribution chart: {output_path}")
            
            return output_path
        except Exception as e:
            self.logger.error(f"Error creating technology distribution chart: {e}")
            return None
    
    def _create_author_distribution_chart(self, servers: List[Dict[str, Any]], output_dir: str, filename: str) -> Optional[str]:
        """
        Create a chart showing the distribution of server authors.
        
        Args:
            servers: List of server data
            output_dir: Directory to save the chart
            filename: Name of the output file
            
        Returns:
            Path to the created file or None if creation failed
        """
        try:
            # Count authors
            author_counts = {}
            for server in servers:
                author = server.get("author", "Unknown")
                if author in author_counts:
                    author_counts[author] += 1
                else:
                    author_counts[author] = 1
            
            if not author_counts:
                return None
            
            # Sort by count and take top 10
            top_authors = sorted(author_counts.items(), key=lambda x: x[1], reverse=True)[:10]
            
            # Create the chart
            plt.figure(figsize=self.figsize, dpi=self.dpi)
            
            authors = [author for author, _ in top_authors]
            counts = [count for _, count in top_authors]
            
            bars = plt.bar(authors, counts, color='lightgreen')
            
            # Add count labels
            for bar in bars:
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2, height + 0.1, f"{height:.0f}", 
                         ha='center', va='bottom')
            
            plt.xlabel('Author')
            plt.ylabel('Number of Servers')
            plt.title('Top Authors in MCP Ecosystem')
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            
            # Save the figure
            output_path = os.path.join(output_dir, filename)
            plt.savefig(output_path)
            plt.close()
            
            self.logger.info(f"Created author distribution chart: {output_path}")
            
            return output_path
        except Exception as e:
            self.logger.error(f"Error creating author distribution chart: {e}")
            return None
    
    def _create_topic_distribution_chart(self, tools: List[Dict[str, Any]], output_dir: str, filename: str) -> Optional[str]:
        """
        Create a chart showing the distribution of tool topics.
        
        Args:
            tools: List of tool data
            output_dir: Directory to save the chart
            filename: Name of the output file
            
        Returns:
            Path to the created file or None if creation failed
        """
        try:
            # Count topics
            topic_counts = {}
            for tool in tools:
                for topic in tool.get("topics", []):
                    if topic in topic_counts:
                        topic_counts[topic] += 1
                    else:
                        topic_counts[topic] = 1
            
            if not topic_counts:
                return None
            
            # Sort by count and take top 15
            top_topics = sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)[:15]
            
            # Create the chart
            plt.figure(figsize=self.figsize, dpi=self.dpi)
            
            topics = [topic for topic, _ in top_topics]
            counts = [count for _, count in top_topics]
            
            bars = plt.barh(topics, counts, color='coral')
            
            # Add count labels
            for bar in bars:
                width = bar.get_width()
                plt.text(width + 0.3, bar.get_y() + bar.get_height()/2, f"{width:.0f}", 
                         ha='left', va='center')
            
            plt.xlabel('Count')
            plt.title('Top Topics in AI Tools')
            plt.tight_layout()
            
            # Save the figure
            output_path = os.path.join(output_dir, filename)
            plt.savefig(output_path)
            plt.close()
            
            self.logger.info(f"Created topic distribution chart: {output_path}")
            
            return output_path
        except Exception as e:
            self.logger.error(f"Error creating topic distribution chart: {e}")
            return None
    
    def _create_tool_popularity_chart(self, tools: List[Dict[str, Any]], output_dir: str, filename: str) -> Optional[str]:
        """
        Create a chart showing the popularity of tools based on votes.
        
        Args:
            tools: List of tool data
            output_dir: Directory to save the chart
            filename: Name of the output file
            
        Returns:
            Path to the created file or None if creation failed
        """
        try:
            # Filter tools with votes data and get top 15
            tools_with_votes = [(tool.get("name", "Unknown"), tool.get("votes_count", 0)) 
                               for tool in tools if tool.get("votes_count", 0) > 0]
            
            if not tools_with_votes:
                return None
            
            # Sort by votes and take top 15
            top_tools = sorted(tools_with_votes, key=lambda x: x[1], reverse=True)[:15]
            
            # Create the chart
            plt.figure(figsize=self.figsize, dpi=self.dpi)
            
            names = [name for name, _ in top_tools]
            votes = [vote for _, vote in top_tools]
            
            bars = plt.barh(names, votes, color='lightblue')
            
            # Add vote labels
            for bar in bars:
                width = bar.get_width()
                plt.text(width + 0.3, bar.get_y() + bar.get_height()/2, f"{width:.0f}", 
                         ha='left', va='center')
            
            plt.xlabel('Votes')
            plt.title('Top AI Tools by Popularity')
            plt.tight_layout()
            
            # Save the figure
            output_path = os.path.join(output_dir, filename)
            plt.savefig(output_path)
            plt.close()
            
            self.logger.info(f"Created tool popularity chart: {output_path}")
            
            return output_path
        except Exception as e:
            self.logger.error(f"Error creating tool popularity chart: {e}")
            return None
    
    def _create_language_distribution_chart(self, repos: List[Dict[str, Any]], output_dir: str, filename: str) -> Optional[str]:
        """
        Create a chart showing the distribution of repository languages.
        
        Args:
            repos: List of repository data
            output_dir: Directory to save the chart
            filename: Name of the output file
            
        Returns:
            Path to the created file or None if creation failed
        """
        try:
            # Count languages
            lang_counts = {}
            for repo in repos:
                lang = repo.get("language", "Unknown")
                if lang in lang_counts:
                    lang_counts[lang] += 1
                else:
                    lang_counts[lang] = 1
            
            if not lang_counts:
                return None
            
            # Remove Unknown if it's the only category
            if len(lang_counts) == 1 and "Unknown" in lang_counts:
                return None
            
            # Sort by count and take top 10
            top_langs = sorted(lang_counts.items(), key=lambda x: x[1], reverse=True)[:10]
            
            # Create the chart
            plt.figure(figsize=self.figsize, dpi=self.dpi)
            
            labels = [lang for lang, _ in top_langs]
            sizes = [count for _, count in top_langs]
            
            # Create a pie chart with percentages
            plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
            plt.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle
            
            plt.title('Programming Languages in MCP-Related Repositories')
            plt.tight_layout()
            
            # Save the figure
            output_path = os.path.join(output_dir, filename)
            plt.savefig(output_path)
            plt.close()
            
            self.logger.info(f"Created language distribution chart: {output_path}")
            
            return output_path
        except Exception as e:
            self.logger.error(f"Error creating language distribution chart: {e}")
            return None
    
    def _create_repository_popularity_chart(self, repos: List[Dict[str, Any]], output_dir: str, filename: str) -> Optional[str]:
        """
        Create a chart showing the popularity of repositories based on stars.
        
        Args:
            repos: List of repository data
            output_dir: Directory to save the chart
            filename: Name of the output file
            
        Returns:
            Path to the created file or None if creation failed
        """
        try:
            # Filter repositories with stars data and get top 10
            repos_with_stars = [(repo.get("name", "Unknown"), repo.get("stars", 0)) 
                               for repo in repos if repo.get("stars", 0) > 0]
            
            if not repos_with_stars:
                return None
            
            # Sort by stars and take top 10
            top_repos = sorted(repos_with_stars, key=lambda x: x[1], reverse=True)[:10]
            
            # Create the chart
            plt.figure(figsize=self.figsize, dpi=self.dpi)
            
            names = [name for name, _ in top_repos]
            stars = [star for _, star in top_repos]
            
            bars = plt.barh(names, stars, color='gold')
            
            # Add star count labels
            for bar in bars:
                width = bar.get_width()
                plt.text(width + 0.3, bar.get_y() + bar.get_height()/2, f"{width:.0f}", 
                         ha='left', va='center')
            
            plt.xlabel('Stars')
            plt.title('Top MCP-Related Repositories by Stars')
            plt.tight_layout()
            
            # Save the figure
            output_path = os.path.join(output_dir, filename)
            plt.savefig(output_path)
            plt.close()
            
            self.logger.info(f"Created repository popularity chart: {output_path}")
            
            return output_path
        except Exception as e:
            self.logger.error(f"Error creating repository popularity chart: {e}")
            return None
    
    def _create_data_source_comparison_chart(self, data_by_type: Dict[str, List[Dict[str, Any]]], output_dir: str, filename: str) -> Optional[str]:
        """
        Create a chart comparing data from different sources.
        
        Args:
            data_by_type: Dictionary mapping data types to lists of data
            output_dir: Directory to save the chart
            filename: Name of the output file
            
        Returns:
            Path to the created file or None if creation failed
        """
        try:
            # Count items from each source
            source_counts = {}
            
            if "servers" in data_by_type:
                server_count = sum(len(data.get("servers", [])) for data in data_by_type["servers"])
                source_counts["MCP Servers"] = server_count
            
            if "tools" in data_by_type:
                tool_count = sum(len(data.get("tools", [])) for data in data_by_type["tools"])
                source_counts["AI Tools"] = tool_count
            
            if "github" in data_by_type:
                repo_count = sum(len(data.get("repositories", [])) for data in data_by_type["github"])
                source_counts["GitHub Repos"] = repo_count
            
            if "twitter" in data_by_type:
                tweet_count = sum(len(data.get("tweets", [])) for data in data_by_type["twitter"])
                source_counts["Tweets"] = tweet_count
            
            if "hackernews" in data_by_type:
                story_count = sum(len(data.get("stories", [])) for data in data_by_type["hackernews"])
                source_counts["HN Stories"] = story_count
            
            if not source_counts:
                return None
            
            # Create the chart
            plt.figure(figsize=self.figsize, dpi=self.dpi)
            
            sources = list(source_counts.keys())
            counts = list(source_counts.values())
            
            bars = plt.bar(sources, counts, color=['skyblue', 'coral', 'gold', 'lightgreen', 'plum'])
            
            # Add count labels
            for bar in bars:
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2, height + 0.5, f"{height:.0f}", 
                         ha='center', va='bottom')
            
            plt.ylabel('Count')
            plt.title('Data Source Comparison')
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            
            # Save the figure
            output_path = os.path.join(output_dir, filename)
            plt.savefig(output_path)
            plt.close()
            
            self.logger.info(f"Created data source comparison chart: {output_path}")
            
            return output_path
        except Exception as e:
            self.logger.error(f"Error creating data source comparison chart: {e}")
            return None
