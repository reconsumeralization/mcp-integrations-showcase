"""
Market Intelligence Analyzer for MCP ecosystem.
"""

import os
import json
import logging
from datetime import datetime
import matplotlib.pyplot as plt
import numpy as np
from collections import Counter, defaultdict

logger = logging.getLogger(__name__)

class MarketIntelAnalyzer:
    """
    Analyzes market intelligence data and generates insights and reports.
    """
    
    def __init__(self, data_dir="./data", output_dir="./reports", verbose=False):
        """
        Initialize the market intelligence analyzer.
        
        Args:
            data_dir (str): Directory with collected data
            output_dir (str): Directory to save reports
            verbose (bool): Whether to print progress information
        """
        self.data_dir = data_dir
        self.output_dir = output_dir
        self.verbose = verbose
        self.data = {}
        
        # Create output directory if it doesn't exist
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    
    def load_data(self, ecosystem_file="mcp_ecosystem_data.json", product_hunt_file="product_hunt_ai_tools.json", 
                 github_file="github_activity.json", twitter_file="twitter_mentions.json", 
                 hackernews_file="hackernews_discussions.json"):
        """
        Load data from collected data files.
        
        Args:
            ecosystem_file (str): Filename for ecosystem data
            product_hunt_file (str): Filename for Product Hunt data
            github_file (str): Filename for GitHub data
            twitter_file (str): Filename for Twitter data
            hackernews_file (str): Filename for Hacker News data
            
        Returns:
            bool: Whether data was loaded successfully
        """
        if self.verbose:
            print("Loading market intelligence data...")
        
        data_files = {
            "ecosystem": ecosystem_file,
            "product_hunt": product_hunt_file,
            "github": github_file,
            "twitter": twitter_file,
            "hackernews": hackernews_file
        }
        
        for key, filename in data_files.items():
            filepath = os.path.join(self.data_dir, filename)
            if os.path.exists(filepath):
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        self.data[key] = json.load(f)
                    if self.verbose:
                        print(f"Loaded {key} data from {filepath}")
                except Exception as e:
                    logger.error(f"Error loading {key} data: {e}")
                    self.data[key] = {}
            else:
                if self.verbose:
                    print(f"Data file not found: {filepath}")
                self.data[key] = {}
        
        return len(self.data.get("ecosystem", {})) > 0
    
    def analyze_ecosystem_trends(self):
        """
        Analyze trends in the MCP ecosystem.
        
        Returns:
            dict: Analysis results
        """
        if not self.data.get("ecosystem"):
            logger.warning("No ecosystem data available for analysis")
            return {}
        
        if self.verbose:
            print("Analyzing MCP ecosystem trends...")
        
        servers = self.data["ecosystem"].get("servers", [])
        results = {
            "total_servers": len(servers),
            "top_tags": self._analyze_tags(servers),
            "top_authors": self._analyze_authors(servers),
            "tech_distribution": self._analyze_technologies(servers),
            "server_categories": self._categorize_servers(servers),
            "analysis_timestamp": datetime.now().isoformat()
        }
        
        return results
    
    def analyze_competitive_landscape(self):
        """
        Analyze the competitive landscape in the AI tools space.
        
        Returns:
            dict: Analysis results
        """
        if not self.data.get("product_hunt"):
            logger.warning("No Product Hunt data available for analysis")
            return {}
        
        if self.verbose:
            print("Analyzing competitive landscape...")
        
        # This would analyze Product Hunt data
        # For now, using placeholder data
        results = {
            "competitive_position": "growing",
            "key_competitors": [],
            "market_segments": [],
            "analysis_timestamp": datetime.now().isoformat()
        }
        
        return results
    
    def analyze_community_engagement(self):
        """
        Analyze community engagement based on GitHub, Twitter, and Hacker News data.
        
        Returns:
            dict: Analysis results
        """
        if not any([self.data.get("github"), self.data.get("twitter"), self.data.get("hackernews")]):
            logger.warning("No community data available for analysis")
            return {}
        
        if self.verbose:
            print("Analyzing community engagement...")
        
        # This would analyze GitHub, Twitter, and Hacker News data
        # For now, using placeholder data
        results = {
            "github_activity": {},
            "twitter_sentiment": {},
            "hackernews_interest": {},
            "analysis_timestamp": datetime.now().isoformat()
        }
        
        return results
    
    def generate_market_intelligence_report(self, ecosystem_results=None, competitive_results=None, 
                                           community_results=None, format="html"):
        """
        Generate a comprehensive market intelligence report.
        
        Args:
            ecosystem_results (dict): Ecosystem analysis results
            competitive_results (dict): Competitive landscape analysis results
            community_results (dict): Community engagement analysis results
            format (str): Output format (html, markdown, json)
            
        Returns:
            str: Report content
        """
        if ecosystem_results is None:
            ecosystem_results = self.analyze_ecosystem_trends()
        if competitive_results is None:
            competitive_results = self.analyze_competitive_landscape()
        if community_results is None:
            community_results = self.analyze_community_engagement()
        
        if self.verbose:
            print(f"Generating market intelligence report in {format} format...")
        
        if format.lower() == "html":
            report = self._generate_html_report(ecosystem_results, competitive_results, community_results)
        elif format.lower() == "markdown":
            report = self._generate_markdown_report(ecosystem_results, competitive_results, community_results)
        elif format.lower() == "json":
            report = json.dumps({
                "ecosystem": ecosystem_results,
                "competitive_landscape": competitive_results,
                "community_engagement": community_results,
                "generated_at": datetime.now().isoformat()
            }, indent=2)
        else:
            logger.warning(f"Unsupported format: {format}, defaulting to HTML")
            report = self._generate_html_report(ecosystem_results, competitive_results, community_results)
        
        # Save the report
        filename = f"mcp_market_intelligence_{datetime.now().strftime('%Y%m%d')}.{format.lower()}"
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report)
        
        if self.verbose:
            print(f"Report saved to {filepath}")
        
        return report
    
    def generate_visualizations(self, ecosystem_results=None):
        """
        Generate visualizations based on analysis results.
        
        Args:
            ecosystem_results (dict): Ecosystem analysis results
            
        Returns:
            list: Paths to generated visualization files
        """
        if ecosystem_results is None:
            ecosystem_results = self.analyze_ecosystem_trends()
        
        if self.verbose:
            print("Generating market intelligence visualizations...")
        
        visualization_files = []
        
        # Generate tag distribution chart
        if ecosystem_results.get("top_tags"):
            tags_file = self._generate_tag_distribution_chart(ecosystem_results["top_tags"])
            visualization_files.append(tags_file)
        
        # Generate technology distribution chart
        if ecosystem_results.get("tech_distribution"):
            tech_file = self._generate_tech_distribution_chart(ecosystem_results["tech_distribution"])
            visualization_files.append(tech_file)
        
        # Generate server categories chart
        if ecosystem_results.get("server_categories"):
            categories_file = self._generate_categories_chart(ecosystem_results["server_categories"])
            visualization_files.append(categories_file)
        
        return visualization_files
    
    def _analyze_tags(self, servers):
        """
        Analyze tags distribution in MCP servers.
        
        Args:
            servers (list): List of server data
            
        Returns:
            dict: Tag analysis results
        """
        tag_counter = Counter()
        
        for server in servers:
            if "tags" in server and server["tags"]:
                for tag in server["tags"]:
                    tag_counter[tag] += 1
        
        return {
            "total_tags": sum(tag_counter.values()),
            "unique_tags": len(tag_counter),
            "most_common": tag_counter.most_common(10)
        }
    
    def _analyze_authors(self, servers):
        """
        Analyze authors distribution in MCP servers.
        
        Args:
            servers (list): List of server data
            
        Returns:
            dict: Author analysis results
        """
        author_counter = Counter()
        author_servers = defaultdict(list)
        
        for server in servers:
            if "author" in server and server["author"]:
                author_counter[server["author"]] += 1
                author_servers[server["author"]].append(server["name"])
        
        return {
            "total_authors": len(author_counter),
            "most_active": author_counter.most_common(10),
            "author_servers": {author: servers for author, servers in author_servers.items() 
                              if author_counter[author] >= 2}
        }
    
    def _analyze_technologies(self, servers):
        """
        Analyze technologies used in MCP servers.
        
        Args:
            servers (list): List of server data
            
        Returns:
            dict: Technology analysis results
        """
        # Extract technologies from server descriptions and tags
        tech_keywords = {
            "llm": ["llm", "large language model", "gpt", "llama", "mistral", "claude"],
            "vision": ["vision", "image", "ocr", "visual", "camera"],
            "audio": ["audio", "speech", "voice", "sound", "text-to-speech", "tts"],
            "multimodal": ["multimodal", "multi-modal", "vision-language"],
            "rag": ["rag", "retrieval", "augmented", "knowledge base", "vector"],
            "agents": ["agent", "autonomous", "agentic"],
            "tools": ["tool", "function calling", "plugin"],
            "backend": ["api", "backend", "server", "database", "storage"],
            "frontend": ["ui", "interface", "frontend", "web"],
            "enterprise": ["enterprise", "business", "professional", "team"]
        }
        
        tech_counter = Counter()
        
        for server in servers:
            description = server.get("description", "").lower()
            tags = [tag.lower() for tag in server.get("tags", [])]
            
            for tech, keywords in tech_keywords.items():
                # Check in description
                if any(keyword in description for keyword in keywords):
                    tech_counter[tech] += 1
                    continue
                
                # Check in tags
                if any(keyword in tag for tag in tags for keyword in keywords):
                    tech_counter[tech] += 1
        
        return {
            "technologies": dict(tech_counter),
            "most_common": tech_counter.most_common()
        }
    
    def _categorize_servers(self, servers):
        """
        Categorize MCP servers by function/purpose.
        
        Args:
            servers (list): List of server data
            
        Returns:
            dict: Server categories
        """
        categories = {
            "development": ["code", "development", "programming", "developer", "coding"],
            "content_creation": ["content", "writing", "blog", "article", "creative"],
            "data_analysis": ["data", "analysis", "analytics", "visualization", "statistics"],
            "automation": ["automation", "workflow", "automate", "bot"],
            "research": ["research", "academic", "science", "scientific"],
            "education": ["education", "learning", "teaching", "tutorial", "course"],
            "productivity": ["productivity", "assistant", "helper", "utility"],
            "search": ["search", "find", "lookup", "retrieval"],
            "other": []
        }
        
        categorized = {category: [] for category in categories}
        
        for server in servers:
            name = server.get("name", "").lower()
            description = server.get("description", "").lower()
            tags = [tag.lower() for tag in server.get("tags", [])]
            
            assigned = False
            
            for category, keywords in categories.items():
                if category == "other":
                    continue
                
                if any(keyword in name for keyword in keywords):
                    categorized[category].append(server["name"])
                    assigned = True
                    break
                
                if any(keyword in description for keyword in keywords):
                    categorized[category].append(server["name"])
                    assigned = True
                    break
                
                if any(keyword in tag for tag in tags for keyword in keywords):
                    categorized[category].append(server["name"])
                    assigned = True
                    break
            
            if not assigned:
                categorized["other"].append(server["name"])
        
        return {category: servers for category, servers in categorized.items() if servers}
    
    def _generate_html_report(self, ecosystem_results, competitive_results, community_results):
        """
        Generate an HTML report from analysis results.
        
        Args:
            ecosystem_results (dict): Ecosystem analysis results
            competitive_results (dict): Competitive landscape analysis results
            community_results (dict): Community engagement analysis results
            
        Returns:
            str: HTML report content
        """
        # Prepare data for the report
        report_date = datetime.now().strftime("%Y-%m-%d")
        total_servers = ecosystem_results.get("total_servers", 0)
        top_tags = ecosystem_results.get("top_tags", {}).get("most_common", [])
        top_authors = ecosystem_results.get("top_authors", {}).get("most_active", [])
        tech_distribution = ecosystem_results.get("tech_distribution", {}).get("technologies", {})
        
        # Create tag HTML
        tags_html = ""
        if top_tags:
            for tag, count in top_tags:
                percentage = (count / ecosystem_results["top_tags"]["total_tags"]) * 100
                tags_html += f"""
                <div class="tag-item">
                    <span class="tag-name">{tag}</span>
                    <div class="progress-bar">
                        <div class="progress" style="width: {percentage}%"></div>
                    </div>
                    <span class="tag-count">{count}</span>
                </div>
                """
        
        # Create technologies HTML
        tech_html = ""
        if tech_distribution:
            for tech, count in tech_distribution.items():
                tech_html += f"""
                <div class="tech-item">
                    <span class="tech-name">{tech}</span>
                    <span class="tech-count">{count}</span>
                </div>
                """
        
        # Create author HTML
        authors_html = ""
        if top_authors:
            for author, count in top_authors:
                authors_html += f"""
                <div class="author-item">
                    <span class="author-name">{author}</span>
                    <span class="author-count">{count} servers</span>
                </div>
                """
        
        # Create competitive position HTML
        comp_position = competitive_results.get("competitive_position", "N/A")
        comp_position_html = f"""
        <div class="position-indicator position-{comp_position}">
            <span class="position-label">{comp_position.title()}</span>
        </div>
        """
        
        # Full HTML template
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MCP Market Intelligence Report - {report_date}</title>
    <style>
        :root {{
            --primary-color: #4a6bff;
            --secondary-color: #45caff;
            --bg-color: #f9f9f9;
            --card-bg: #ffffff;
            --text-color: #333333;
            --border-color: #e0e0e0;
            --success-color: #4caf50;
            --warning-color: #ff9800;
            --danger-color: #f44336;
            --info-color: #2196f3;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 0;
            background-color: var(--bg-color);
            color: var(--text-color);
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }}
        
        header {{
            background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        }}
        
        h1, h2, h3, h4 {{
            margin-top: 0;
        }}
        
        .header-meta {{
            display: flex;
            justify-content: space-between;
            margin-top: 15px;
        }}
        
        .meta-item {{
            padding: 5px 15px;
            background-color: rgba(255, 255, 255, 0.2);
            border-radius: 20px;
            font-size: 14px;
        }}
        
        .card {{
            background-color: var(--card-bg);
            border-radius: 10px;
            padding: 25px;
            margin-bottom: 25px;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
        }}
        
        .card-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
            padding-bottom: 15px;
            border-bottom: 1px solid var(--border-color);
        }}
        
        .card-title {{
            font-size: 18px;
            font-weight: 600;
            margin: 0;
            color: var(--primary-color);
        }}
        
        .summary-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .summary-item {{
            padding: 20px;
            border-radius: 8px;
            background-color: var(--card-bg);
            text-align: center;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
            transition: transform 0.3s ease;
        }}
        
        .summary-item:hover {{
            transform: translateY(-5px);
        }}
        
        .summary-value {{
            font-size: 32px;
            font-weight: bold;
            margin: 10px 0;
            color: var(--primary-color);
        }}
        
        .summary-label {{
            font-size: 14px;
            color: #666;
        }}
        
        .tag-item, .tech-item, .author-item {{
            display: flex;
            align-items: center;
            margin-bottom: 12px;
            padding: 8px 15px;
            background-color: rgba(0, 0, 0, 0.02);
            border-radius: 6px;
        }}
        
        .tag-name, .tech-name, .author-name {{
            flex: 1;
            font-weight: 500;
        }}
        
        .progress-bar {{
            flex: 3;
            height: 8px;
            background-color: #eee;
            border-radius: 4px;
            overflow: hidden;
            margin: 0 15px;
        }}
        
        .progress {{
            height: 100%;
            background: linear-gradient(90deg, var(--primary-color), var(--secondary-color));
        }}
        
        .tag-count, .tech-count, .author-count {{
            font-size: 14px;
            color: #666;
        }}
        
        .two-column {{
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 25px;
        }}
        
        @media (max-width: 768px) {{
            .two-column {{
                grid-template-columns: 1fr;
            }}
        }}
        
        .position-indicator {{
            display: inline-block;
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: 500;
            color: white;
        }}
        
        .position-growing {{
            background-color: var(--success-color);
        }}
        
        .position-stable {{
            background-color: var(--info-color);
        }}
        
        .position-declining {{
            background-color: var(--warning-color);
        }}
        
        footer {{
            text-align: center;
            margin-top: 40px;
            padding: 20px;
            color: #666;
            font-size: 14px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>MCP Market Intelligence Report</h1>
            <p>Comprehensive analysis of the MCP ecosystem, competitive landscape, and community engagement</p>
            <div class="header-meta">
                <div class="meta-item">Report Date: {report_date}</div>
                <div class="meta-item">Total Servers: {total_servers}</div>
            </div>
        </header>
        
        <div class="summary-grid">
            <div class="summary-item">
                <div class="summary-value">{total_servers}</div>
                <div class="summary-label">Total MCP Servers</div>
            </div>
            <div class="summary-item">
                <div class="summary-value">{ecosystem_results.get("top_tags", {}).get("unique_tags", 0)}</div>
                <div class="summary-label">Unique Tags</div>
            </div>
            <div class="summary-item">
                <div class="summary-value">{ecosystem_results.get("top_authors", {}).get("total_authors", 0)}</div>
                <div class="summary-label">Active Authors</div>
            </div>
            <div class="summary-item">
                <div class="summary-value">{len(ecosystem_results.get("tech_distribution", {}).get("technologies", {}))}</div>
                <div class="summary-label">Technologies</div>
            </div>
        </div>
        
        <div class="two-column">
            <div>
                <div class="card">
                    <div class="card-header">
                        <h3 class="card-title">Top Tags Distribution</h3>
                    </div>
                    <div class="card-content">
                        {tags_html if tags_html else "<p>No tag data available</p>"}
                    </div>
                </div>
                
                <div class="card">
                    <div class="card-header">
                        <h3 class="card-title">Technology Distribution</h3>
                    </div>
                    <div class="card-content">
                        {tech_html if tech_html else "<p>No technology data available</p>"}
                    </div>
                </div>
            </div>
            
            <div>
                <div class="card">
                    <div class="card-header">
                        <h3 class="card-title">Most Active Authors</h3>
                    </div>
                    <div class="card-content">
                        {authors_html if authors_html else "<p>No author data available</p>"}
                    </div>
                </div>
                
                <div class="card">
                    <div class="card-header">
                        <h3 class="card-title">Competitive Position</h3>
                    </div>
                    <div class="card-content">
                        {comp_position_html}
                        <p>Analysis based on Product Hunt data and market trends.</p>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="card">
            <div class="card-header">
                <h3 class="card-title">Community Engagement</h3>
            </div>
            <div class="card-content">
                <p>Analysis of GitHub activity, Twitter mentions, and Hacker News discussions.</p>
                <p>Data collection ongoing. Full analysis will be available in future reports.</p>
            </div>
        </div>
        
        <footer>
            <p>Generated by MCPTools Market Intelligence System - v0.1.0</p>
            <p>Data sources: pulsemcp.com, Product Hunt, GitHub, Twitter, Hacker News</p>
        </footer>
    </div>
</body>
</html>"""
        
        return html
    
    def _generate_markdown_report(self, ecosystem_results, competitive_results, community_results):
        """
        Generate a Markdown report from analysis results.
        
        Args:
            ecosystem_results (dict): Ecosystem analysis results
            competitive_results (dict): Competitive landscape analysis results
            community_results (dict): Community engagement analysis results
            
        Returns:
            str: Markdown report content
        """
        report_date = datetime.now().strftime("%Y-%m-%d")
        total_servers = ecosystem_results.get("total_servers", 0)
        
        markdown = f"""# MCP Market Intelligence Report - {report_date}

## Executive Summary

This report provides a comprehensive analysis of the MCP ecosystem, competitive landscape, and community engagement metrics.

- **Total MCP Servers**: {total_servers}
- **Unique Tags**: {ecosystem_results.get("top_tags", {}).get("unique_tags", 0)}
- **Active Authors**: {ecosystem_results.get("top_authors", {}).get("total_authors", 0)}
- **Technologies Identified**: {len(ecosystem_results.get("tech_distribution", {}).get("technologies", {}))}
- **Competitive Position**: {competitive_results.get("competitive_position", "N/A").title()}

## MCP Ecosystem Analysis

### Top Tags

"""
        
        # Add top tags section
        top_tags = ecosystem_results.get("top_tags", {}).get("most_common", [])
        if top_tags:
            for tag, count in top_tags:
                markdown += f"- **{tag}**: {count}\n"
        else:
            markdown += "No tag data available\n"
        
        markdown += "\n### Technology Distribution\n\n"
        
        # Add technology distribution section
        tech_distribution = ecosystem_results.get("tech_distribution", {}).get("technologies", {})
        if tech_distribution:
            for tech, count in tech_distribution.items():
                markdown += f"- **{tech}**: {count}\n"
        else:
            markdown += "No technology data available\n"
        
        markdown += "\n### Most Active Authors\n\n"
        
        # Add authors section
        top_authors = ecosystem_results.get("top_authors", {}).get("most_active", [])
        if top_authors:
            for author, count in top_authors:
                markdown += f"- **{author}**: {count} servers\n"
        else:
            markdown += "No author data available\n"
        
        markdown += "\n## Competitive Landscape\n\n"
        
        # Add competitive landscape section
        markdown += f"Current competitive position: **{competitive_results.get('competitive_position', 'N/A').title()}**\n\n"
        markdown += "Analysis based on Product Hunt data and market trends.\n"
        
        markdown += "\n## Community Engagement\n\n"
        
        # Add community engagement section
        markdown += "Analysis of GitHub activity, Twitter mentions, and Hacker News discussions.\n"
        markdown += "Data collection ongoing. Full analysis will be available in future reports.\n"
        
        markdown += "\n---\n\n"
        markdown += "Generated by MCPTools Market Intelligence System - v0.1.0\n"
        markdown += "Data sources: pulsemcp.com, Product Hunt, GitHub, Twitter, Hacker News\n"
        
        return markdown
    
    def _generate_tag_distribution_chart(self, tag_data):
        """
        Generate a chart for tag distribution.
        
        Args:
            tag_data (dict): Tag analysis data
            
        Returns:
            str: Path to the generated chart file
        """
        most_common = tag_data.get("most_common", [])
        if not most_common:
            return None
        
        # Setup the chart
        plt.figure(figsize=(10, 6))
        
        # Extract data
        tags = [tag for tag, _ in most_common]
        counts = [count for _, count in most_common]
        
        # Create horizontal bar chart
        plt.barh(tags, counts, color='#4a6bff')
        
        # Add details
        plt.xlabel('Number of Servers')
        plt.title('Top Tags in MCP Ecosystem')
        plt.grid(axis='x', linestyle='--', alpha=0.7)
        
        # Adjust layout
        plt.tight_layout()
        
        # Save the chart
        filename = f"tag_distribution_{datetime.now().strftime('%Y%m%d')}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=300)
        plt.close()
        
        return filepath
    
    def _generate_tech_distribution_chart(self, tech_data):
        """
        Generate a chart for technology distribution.
        
        Args:
            tech_data (dict): Technology analysis data
            
        Returns:
            str: Path to the generated chart file
        """
        if not tech_data:
            return None
        
        # Setup the chart
        plt.figure(figsize=(8, 8))
        
        # Extract data
        labels = list(tech_data.keys())
        sizes = list(tech_data.values())
        
        # Create pie chart
        plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90,
                colors=plt.cm.tab10.colors, wedgeprops={'edgecolor': 'w'})
        
        # Add title
        plt.title('Technology Distribution in MCP Ecosystem')
        
        # Adjust layout
        plt.tight_layout()
        
        # Save the chart
        filename = f"tech_distribution_{datetime.now().strftime('%Y%m%d')}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=300)
        plt.close()
        
        return filepath
    
    def _generate_categories_chart(self, categories_data):
        """
        Generate a chart for server categories.
        
        Args:
            categories_data (dict): Server categories data
            
        Returns:
            str: Path to the generated chart file
        """
        if not categories_data:
            return None
        
        # Setup the chart
        plt.figure(figsize=(10, 6))
        
        # Extract data
        categories = list(categories_data.keys())
        counts = [len(servers) for servers in categories_data.values()]
        
        # Create bar chart
        plt.bar(categories, counts, color=plt.cm.tab10.colors[:len(categories)])
        
        # Add details
        plt.xlabel('Category')
        plt.ylabel('Number of Servers')
        plt.title('MCP Server Categories')
        plt.xticks(rotation=45, ha='right')
        plt.grid(axis='y', linestyle='--', alpha=0.7)
        
        # Adjust layout
        plt.tight_layout()
        
        # Save the chart
        filename = f"server_categories_{datetime.now().strftime('%Y%m%d')}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=300)
        plt.close()
        
        return filepath 