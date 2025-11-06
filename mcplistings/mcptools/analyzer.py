"""
MCP Analyzer module for analyzing server data and extracting insights
"""

import json
import re
import os
from collections import Counter, defaultdict
from datetime import datetime

class MCP_Analyzer:
    """
    A class for analyzing MCP server data and extracting insights
    """
    
    def __init__(self, data=None, verbose=True):
        """
        Initialize the analyzer
        
        Args:
            data (list): List of server data dictionaries
            verbose (bool): Whether to print progress information
        """
        self.verbose = verbose
        self.data = data or []
        self.categories = {
            'Database': ['database', 'sql', 'mysql', 'postgres', 'mongodb', 'redis', 'sqlite'],
            'Cloud': ['aws', 'azure', 'gcp', 'cloudflare', 'cloud'],
            'Browser Automation': ['playwright', 'puppeteer', 'browser', 'selenium'],
            'Developer Tools': ['git', 'code', 'editor', 'ide', 'terminal', 'compiler'],
            'Search': ['search', 'find', 'query', 'lookup'],
            'AI/ML': ['ai', 'ml', 'openai', 'langchain', 'llm', 'gpt', 'claude', 'anthropic'],
            'Web Development': ['react', 'vue', 'angular', 'web', 'html', 'css', 'javascript'],
            'Mobile': ['android', 'ios', 'swift', 'kotlin', 'react native', 'flutter'],
            'DevOps': ['docker', 'kubernetes', 'terraform', 'ansible', 'jenkins', 'ci/cd'],
            'Design': ['figma', 'design', 'ui', 'ux'],
            'Communication': ['slack', 'discord', 'teams', 'chat'],
            'Documentation': ['docs', 'documentation', 'markdown'],
            'Social Media': ['twitter', 'reddit', 'social'],
            'E-commerce': ['commerce', 'shop', 'stripe', 'payment'],
            'Security': ['security', 'auth', 'authentication', 'authorization']
        }
        self.tech_keywords = [
            'python', 'javascript', 'typescript', 'node', 'react', 'vue', 'angular',
            'rust', 'go', 'golang', 'ruby', 'rails', 'php', 'laravel', 'django',
            'flask', 'express', 'next.js', 'springboot', 'java', 'kotlin', 'swift',
            'c#', '.net', 'csharp', 'postgres', 'postgresql', 'mysql', 'mongodb', 'redis', 'elasticsearch',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'graphql',
            'rest', 'websocket', 'openai', 'llm', 'ai', 'machine learning', 'ml',
            'playwright', 'puppeteer', 'cypress', 'selenium', 'github', 'gitlab', 'bitbucket',
            'figma', 'zod', 'prisma', 'supabase', 'firebase', 'vercel', 'netlify',
            'stripe', 'twilio', 'sendgrid', 'algolia', 'auth0', 'clerk', 'cognito',
            'unity', 'unreal', 'godot', 'blender', 'pytorch', 'tensorflow', 'huggingface',
            'notion', 'slack', 'discord'
        ]
        
        # Analysis results
        self.tag_data = []
        self.author_data = []
        self.server_id_data = []
        self.tech_data = []
        self.tool_data = []
        self.category_data = []
        self.servers_with_tools = 0
    
    def log(self, message):
        """Print a log message if verbose mode is on"""
        if self.verbose:
            print(message)
    
    def load_data(self, filepath):
        """
        Load server data from a JSON file
        
        Args:
            filepath (str): Path to the JSON file
            
        Returns:
            list: List of server data dictionaries
        """
        self.log(f"Loading data from {filepath}...")
        with open(filepath, 'r', encoding='utf-8') as f:
            self.data = json.load(f)
        self.log(f"Loaded {len(self.data)} server records")
        return self.data
    
    def analyze_tags(self):
        """
        Analyze tags from server data
        
        Returns:
            list: List of (tag, count) tuples
        """
        self.log("Analyzing tags...")
        # Collect all tags
        all_tags = []
        for server in self.data:
            all_tags.extend(server.get('tags', []))
        
        # Count tags
        tag_counts = Counter(all_tags)
        
        # Return top 20 tags
        self.tag_data = tag_counts.most_common(20)
        return self.tag_data
    
    def analyze_authors(self):
        """
        Analyze authors from server data
        
        Returns:
            list: List of (author, count) tuples
        """
        self.log("Analyzing authors...")
        # Count authors
        authors = Counter()
        for server in self.data:
            author = server.get('author', '').strip()
            if author:
                authors[author] += 1
            else:
                # Try to extract author from id
                server_id = server.get('id', '')
                if '-' in server_id:
                    potential_author = server_id.split('-')[0]
                    if potential_author and potential_author != 'modelcontextprotocol':
                        authors[f"{potential_author} (from ID)"] += 1
        
        # Return top 15 authors
        self.author_data = authors.most_common(15)
        return self.author_data
    
    def analyze_server_ids(self):
        """
        Analyze patterns in server IDs
        
        Returns:
            list: List of (prefix, count) tuples
        """
        self.log("Analyzing server IDs...")
        # Analyze patterns in server IDs
        prefixes = Counter()
        
        for server in self.data:
            server_id = server.get('id', '')
            if server_id:
                parts = server_id.split('-')
                if parts:
                    prefix = parts[0]
                    prefixes[prefix] += 1
        
        self.server_id_data = prefixes.most_common(15)
        return self.server_id_data
    
    def extract_technologies(self):
        """
        Extract technologies mentioned in server data
        
        Returns:
            list: List of (technology, count) tuples
        """
        self.log("Extracting technologies...")
        tech_regex = r'\b(' + '|'.join(self.tech_keywords) + r')\b'
        pattern = re.compile(tech_regex, re.IGNORECASE)
        
        # Count technologies
        tech_counts = Counter()
        
        for server in self.data:
            # Check name, description, and id for technologies
            name = server.get('name', '')
            desc = server.get('description', '')
            server_id = server.get('id', '')
            
            # Combine text for analysis
            text = f"{name} {desc} {server_id}"
            
            # Find all matching technologies
            matches = pattern.findall(text.lower())
            tech_counts.update(matches)
        
        # Return top 20 technologies
        self.tech_data = tech_counts.most_common(20)
        return self.tech_data
    
    def analyze_tools(self):
        """
        Analyze tools provided by servers
        
        Returns:
            tuple: (list of (tool, count) tuples, count of servers with tools)
        """
        self.log("Analyzing tools...")
        # Analyze tools provided by servers
        tool_counts = Counter()
        servers_with_tools = 0
        
        for server in self.data:
            tools = server.get('tools', [])
            if tools:
                servers_with_tools += 1
                for tool in tools:
                    tool_name = tool.get('name', '')
                    if tool_name:
                        tool_counts[tool_name] += 1
        
        self.tool_data = tool_counts.most_common(40)
        self.servers_with_tools = servers_with_tools
        return self.tool_data, self.servers_with_tools
    
    def categorize_servers(self):
        """
        Categorize servers based on their content
        
        Returns:
            list: List of (category, count) tuples
        """
        self.log("Categorizing servers...")
        # Initialize counters for each category
        category_counts = {category: 0 for category in self.categories}
        
        for server in self.data:
            name = server.get('name', '').lower()
            desc = server.get('description', '').lower()
            server_id = server.get('id', '').lower()
            
            # Combine text for categorization
            text = f"{name} {desc} {server_id}"
            
            # Check each category's keywords
            for category, keywords in self.categories.items():
                for keyword in keywords:
                    if keyword in text:
                        category_counts[category] += 1
                        break
        
        # Sort by count and return
        self.category_data = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)
        return self.category_data
    
    def get_all_tools(self):
        """
        Extract all tools from server data
        
        Returns:
            list: List of all tool dictionaries
        """
        all_tools = []
        
        for server in self.data:
            tools = server.get('tools', [])
            for tool in tools:
                # Add server information to each tool
                tool['server_id'] = server.get('id', '')
                tool['server_name'] = server.get('name', '')
                tool['server_url'] = server.get('url', '')
                all_tools.append(tool)
        
        return all_tools
    
    def run_all_analyses(self):
        """
        Run all analyses at once
        
        Returns:
            dict: Dictionary with all analysis results
        """
        self.analyze_tags()
        self.analyze_authors()
        self.analyze_server_ids()
        self.extract_technologies()
        self.analyze_tools()
        self.categorize_servers()
        
        return {
            'tag_data': self.tag_data,
            'author_data': self.author_data,
            'server_id_data': self.server_id_data,
            'tech_data': self.tech_data,
            'tool_data': self.tool_data,
            'category_data': self.category_data,
            'servers_with_tools': self.servers_with_tools
        }
    
    def generate_report(self, output_filepath="mcp_analysis_report.md"):
        """
        Generate a Markdown report with analysis results
        
        Args:
            output_filepath (str): Path to the output file
            
        Returns:
            str: Path to the generated report
        """
        self.log("Generating report...")
        
        # Make sure all analyses have been run
        if not self.category_data:
            self.run_all_analyses()
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        report = f"""# MCP Servers Analysis Report
*Generated on: {timestamp}*

## Overview
- Total servers analyzed: {len(self.data)}
- Servers with tools: {self.servers_with_tools} ({round(self.servers_with_tools/max(1, len(self.data))*100, 2)}%)

## Server Categories
| Category | Count |
|----------|-------|
"""
        
        for category, count in self.category_data:
            if count > 0:
                report += f"| {category} | {count} |\n"
        
        report += """
## Top Tools
| Tool Name | Count |
|-----------|-------|
"""
        
        for tool, count in self.tool_data:
            report += f"| {tool} | {count} |\n"
            
        report += """
## Top Tags
| Tag | Count |
|-----|-------|
"""
        
        for tag, count in self.tag_data:
            report += f"| {tag} | {count} |\n"
            
        report += """
## Top Technologies
| Technology | Count |
|------------|-------|
"""
        
        for tech, count in self.tech_data:
            report += f"| {tech} | {count} |\n"
            
        report += """
## Top Authors
| Author | Count |
|--------|-------|
"""
        
        for author, count in self.author_data:
            report += f"| {author} | {count} |\n"
            
        report += """
## Server ID Prefixes
| Prefix | Count |
|--------|-------|
"""
        
        for prefix, count in self.server_id_data:
            report += f"| {prefix} | {count} |\n"
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(output_filepath) or '.', exist_ok=True)
        
        # Write the report to a file
        with open(output_filepath, 'w', encoding='utf-8') as f:
            f.write(report)
        
        self.log(f"Analysis report generated: {output_filepath}")
        return output_filepath 