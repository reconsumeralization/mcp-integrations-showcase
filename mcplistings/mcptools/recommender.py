"""
MCP Recommender module for recommending MCP tools for specific scenarios
"""

import json
import os
import re
from collections import defaultdict

class MCP_Recommender:
    """
    A class for recommending MCP tools for specific scenarios
    """
    
    def __init__(self, tools=None, verbose=True):
        """
        Initialize the recommender
        
        Args:
            tools (list): List of tool dictionaries
            verbose (bool): Whether to print progress information
        """
        self.verbose = verbose
        self.tools = tools or []
        
        # Define scenarios with relevant keywords
        self.scenarios = {
            'web_development': [
                'html', 'css', 'javascript', 'web', 'frontend', 'react', 'vue', 'angular',
                'browser', 'dom', 'webpage', 'website', 'http', 'api'
            ],
            'data_science': [
                'data', 'analysis', 'statistics', 'ml', 'machine learning', 'ai',
                'model', 'training', 'dataset', 'pandas', 'numpy', 'classification',
                'regression', 'clustering', 'prediction'
            ],
            'devops': [
                'deploy', 'infrastructure', 'container', 'docker', 'kubernetes',
                'cloud', 'aws', 'azure', 'gcp', 'server', 'scaling', 'monitoring',
                'ci/cd', 'pipeline', 'automation'
            ],
            'backend_development': [
                'api', 'server', 'database', 'sql', 'mongodb', 'redis', 'orm',
                'rest', 'graphql', 'microservices', 'authentication', 'authorization'
            ],
            'mobile_development': [
                'mobile', 'ios', 'android', 'react native', 'flutter', 'swift',
                'kotlin', 'app', 'smartphone', 'tablet'
            ],
            'security': [
                'security', 'authentication', 'authorization', 'encryption',
                'vulnerability', 'penetration testing', 'hacking', 'firewall',
                'csrf', 'xss', 'sql injection'
            ],
            'natural_language_processing': [
                'nlp', 'text', 'language', 'sentiment', 'entity', 'translation',
                'tokenization', 'embedding', 'transformer', 'bert', 'gpt'
            ],
            'testing': [
                'test', 'testing', 'unit test', 'integration test', 'e2e',
                'selenium', 'mock', 'stub', 'assertion', 'coverage'
            ],
            'productivity': [
                'productivity', 'automation', 'workflow', 'task', 'project',
                'management', 'time', 'efficiency', 'communication'
            ],
            'design': [
                'design', 'ui', 'ux', 'interface', 'figma', 'sketch', 'prototype',
                'wireframe', 'mockup', 'user experience'
            ]
        }
        
        # Precompute scenario patterns
        self.scenario_patterns = {}
        for scenario, keywords in self.scenarios.items():
            pattern = r'\b(' + '|'.join(keywords) + r')\b'
            self.scenario_patterns[scenario] = re.compile(pattern, re.IGNORECASE)
    
    def log(self, message):
        """Print a log message if verbose mode is on"""
        if self.verbose:
            print(message)
    
    def load_tools(self, filepath):
        """
        Load tools from a JSON file
        
        Args:
            filepath (str): Path to the JSON file
            
        Returns:
            list: List of tool dictionaries
        """
        self.log(f"Loading tools from {filepath}...")
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        # Handle different file formats
        if isinstance(data, dict) and 'tools' in data:
            self.tools = data['tools']
        elif isinstance(data, list):
            self.tools = data
            
        self.log(f"Loaded {len(self.tools)} tools")
        return self.tools
    
    def match_tool_to_scenario(self, tool, scenario):
        """
        Calculate how well a tool matches a scenario
        
        Args:
            tool (dict): Tool dictionary
            scenario (str): Scenario name
            
        Returns:
            float: Match score between 0 and 1
        """
        # Get scenario keywords and pattern
        pattern = self.scenario_patterns.get(scenario)
        if not pattern:
            return 0
            
        # Get tool information
        name = tool.get('name', '').lower()
        description = tool.get('description', '').lower()
        server_name = tool.get('server_name', '').lower()
        
        # Combine text for matching
        text = f"{name} {description} {server_name}"
        
        # Count matches
        matches = pattern.findall(text)
        
        # Calculate score based on number of matches and text length
        if not matches:
            return 0
            
        score = min(1.0, len(matches) / 5)  # Cap at 1.0
        return score
    
    def recommend_tools_for_scenario(self, scenario, count=10):
        """
        Recommend tools for a specific predefined scenario
        
        Args:
            scenario (str): Scenario name
            count (int): Number of tools to recommend
            
        Returns:
            list: List of recommended tools
        """
        if not self.tools:
            self.log("No tools available. Please load tools first.")
            return []
            
        if scenario not in self.scenarios:
            self.log(f"Unknown scenario: {scenario}")
            return []
            
        self.log(f"Recommending tools for scenario: {scenario}")
        
        # Score all tools for this scenario
        scored_tools = []
        for tool in self.tools:
            score = self.match_tool_to_scenario(tool, scenario)
            if score > 0:
                scored_tools.append((tool, score))
        
        # Sort by score
        scored_tools.sort(key=lambda x: x[1], reverse=True)
        
        # Return top N tools
        recommended_tools = [tool for tool, score in scored_tools[:count]]
        
        self.log(f"Found {len(recommended_tools)} tools for scenario: {scenario}")
        return recommended_tools
    
    def recommend_tools_for_query(self, query, count=10):
        """
        Recommend tools based on a free-text query
        
        Args:
            query (str): User query
            count (int): Number of tools to recommend
            
        Returns:
            list: List of recommended tools
        """
        if not self.tools:
            self.log("No tools available. Please load tools first.")
            return []
            
        self.log(f"Recommending tools for query: {query}")
        
        # First, try to match the query to known scenarios
        scenario_scores = {}
        for scenario, pattern in self.scenario_patterns.items():
            matches = pattern.findall(query.lower())
            scenario_scores[scenario] = len(matches)
        
        # Get the top matching scenario
        top_scenario = max(scenario_scores.items(), key=lambda x: x[1])[0]
        top_scenario_score = scenario_scores[top_scenario]
        
        # If we have a good match with a scenario, use that
        if top_scenario_score > 0:
            self.log(f"Query matches scenario: {top_scenario}")
            recommended_tools = self.recommend_tools_for_scenario(top_scenario, count)
        else:
            # Otherwise, do direct keyword matching
            self.log("No matching scenario, using direct keyword matching")
            
            # Create pattern from query words
            query_words = re.findall(r'\b\w+\b', query.lower())
            if not query_words:
                return []
                
            pattern = r'\b(' + '|'.join(query_words) + r')\b'
            query_pattern = re.compile(pattern, re.IGNORECASE)
            
            # Score tools based on query word matches
            scored_tools = []
            for tool in self.tools:
                name = tool.get('name', '').lower()
                description = tool.get('description', '').lower()
                server_name = tool.get('server_name', '').lower()
                
                text = f"{name} {description} {server_name}"
                matches = query_pattern.findall(text)
                
                if matches:
                    # Calculate score based on number of unique matches and their importance
                    unique_matches = set(matches)
                    score = min(1.0, len(unique_matches) / len(query_words))
                    scored_tools.append((tool, score))
            
            # Sort by score
            scored_tools.sort(key=lambda x: x[1], reverse=True)
            
            # Return top N tools
            recommended_tools = [tool for tool, score in scored_tools[:count]]
        
        self.log(f"Recommending {len(recommended_tools)} tools for query")
        return recommended_tools
    
    def generate_tools_for_scenario(self, scenario, output_filepath=None, count=10):
        """
        Generate a Cursor-compatible tools file for a specific scenario
        
        Args:
            scenario (str): Scenario name or query
            output_filepath (str): Path to the output file (optional)
            count (int): Number of tools to include
            
        Returns:
            dict: Tools file content
        """
        # Check if scenario is a predefined one or a custom query
        if scenario in self.scenarios:
            recommended_tools = self.recommend_tools_for_scenario(scenario, count)
            title = f"MCP Tools for {scenario.replace('_', ' ').title()}"
        else:
            recommended_tools = self.recommend_tools_for_query(scenario, count)
            title = f"MCP Tools for {scenario}"
        
        # Format tools for Cursor
        cursor_tools = []
        for tool in recommended_tools:
            # Extract tool information
            name = tool.get('name', '')
            description = tool.get('description', '')
            parameters = tool.get('parameters', {})
            server_name = tool.get('server_name', '')
            server_url = tool.get('server_url', '')
            
            # Create a cursor-compatible tool
            cursor_tool = {
                "name": name,
                "description": f"{description} (from {server_name})",
                "parameters": parameters
            }
            
            # Add source information
            cursor_tool["metadata"] = {
                "source": server_url,
                "server_name": server_name
            }
            
            cursor_tools.append(cursor_tool)
        
        # Create the tools file content
        tools_file = {
            "schemaVersion": 1,
            "description": title,
            "tools": cursor_tools
        }
        
        # Write to file if requested
        if output_filepath:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(output_filepath) or '.', exist_ok=True)
            
            with open(output_filepath, 'w', encoding='utf-8') as f:
                json.dump(tools_file, f, indent=2)
            
            self.log(f"Generated tools file for scenario '{scenario}': {output_filepath}")
        
        return tools_file
    
    def generate_scenario_report(self, output_filepath="mcp_scenario_report.md", count=10):
        """
        Generate a Markdown report with tool recommendations for all scenarios
        
        Args:
            output_filepath (str): Path to the output file
            count (int): Number of tools to recommend per scenario
            
        Returns:
            str: Path to the generated report
        """
        self.log("Generating scenario report...")
        
        report = """# MCP Tool Recommendations by Scenario

This report contains tool recommendations for various development scenarios.
"""
        
        # Add recommendations for each scenario
        for scenario, keywords in sorted(self.scenarios.items()):
            scenario_title = scenario.replace('_', ' ').title()
            report += f"\n## {scenario_title}\n\n"
            
            # Add scenario description
            report += f"*Keywords: {', '.join(keywords[:5])}{'...' if len(keywords) > 5 else ''}*\n\n"
            
            # Get tools for this scenario
            tools = self.recommend_tools_for_scenario(scenario, count)
            
            if not tools:
                report += "*No tools found for this scenario*\n\n"
                continue
                
            # Add tools
            for i, tool in enumerate(tools, 1):
                name = tool.get('name', '')
                description = tool.get('description', '')
                server_name = tool.get('server_name', '')
                server_url = tool.get('server_url', '')
                
                report += f"### {i}. {name}\n"
                report += f"- **Description:** {description}\n"
                report += f"- **Server:** [{server_name}]({server_url})\n\n"
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(output_filepath) or '.', exist_ok=True)
        
        # Write to file
        with open(output_filepath, 'w', encoding='utf-8') as f:
            f.write(report)
        
        self.log(f"Generated scenario report: {output_filepath}")
        return output_filepath 