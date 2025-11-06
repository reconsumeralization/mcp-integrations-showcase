"""
MCP Tool Recommender

A module that organizes and recommends MCP tools based on different development scenarios.
"""

import json
import os
from collections import Counter, defaultdict
from typing import Dict, List, Set, Tuple, Optional

class ToolRecommender:
    """
    A class that recommends MCP tools based on various development scenarios.
    
    This class analyzes MCP server data to identify the most relevant tools
    for different development scenarios, eliminates duplicates, and optimizes
    the selection based on tool popularity, utility, and relevance.
    """
    
    def __init__(self, server_data: Optional[Dict] = None, server_file: Optional[str] = None):
        """
        Initialize the ToolRecommender with server data.
        
        Args:
            server_data: Dictionary containing server data
            server_file: Path to a JSON file containing server data
        """
        if server_data:
            self.server_data = server_data
        elif server_file and os.path.exists(server_file):
            with open(server_file, 'r') as f:
                self.server_data = json.load(f)
        else:
            self.server_data = {}
            
        self.all_tools = self._extract_all_tools()
        self.tool_categories = self._categorize_tools()
        self.tool_popularity = self._calculate_tool_popularity()
        
    def _extract_all_tools(self) -> List[Dict]:
        """Extract all tools from the server data."""
        all_tools = []
        
        for server_url, server_info in self.server_data.items():
            if "tools" in server_info:
                for tool in server_info["tools"]:
                    # Add source server info to each tool
                    tool_copy = dict(tool)
                    tool_copy["_source_server"] = server_url
                    all_tools.append(tool_copy)
                    
        return all_tools
    
    def _categorize_tools(self) -> Dict[str, List[Dict]]:
        """Categorize tools by their functionality."""
        categories = defaultdict(list)
        
        # Define category keywords for automatic categorization
        category_keywords = {
            "code_generation": ["generate", "create", "write", "implement", "code"],
            "data_analysis": ["analyze", "data", "statistics", "metrics", "report"],
            "testing": ["test", "debug", "validate", "verify", "check"],
            "documentation": ["document", "explain", "describe", "comment"],
            "deployment": ["deploy", "publish", "release", "upload"],
            "security": ["security", "scan", "vulnerability", "protect"],
            "database": ["database", "query", "sql", "db", "storage"],
            "ai": ["ai", "ml", "model", "predict", "classify"],
            "web": ["web", "http", "api", "request", "frontend"],
            "mobile": ["mobile", "android", "ios", "app"],
            "devops": ["ci", "cd", "pipeline", "automate", "build"],
            "utilities": ["utility", "helper", "convert", "transform"]
        }
        
        for tool in self.all_tools:
            name = tool.get("name", "").lower()
            description = tool.get("description", "").lower()
            
            # Determine the most appropriate category
            tool_categories = []
            for category, keywords in category_keywords.items():
                relevance = 0
                for keyword in keywords:
                    if keyword in name:
                        relevance += 3
                    if keyword in description:
                        relevance += 1
                        
                if relevance > 0:
                    tool_categories.append((category, relevance))
            
            # Assign to most relevant category or "misc" if none found
            if tool_categories:
                top_category = sorted(tool_categories, key=lambda x: x[1], reverse=True)[0][0]
                categories[top_category].append(tool)
            else:
                categories["misc"].append(tool)
                
        return categories
    
    def _calculate_tool_popularity(self) -> Dict[str, int]:
        """Calculate the popularity of each tool across servers."""
        tool_counter = Counter()
        
        for tool in self.all_tools:
            tool_name = tool.get("name", "")
            if tool_name:
                tool_counter[tool_name] += 1
                
        return dict(tool_counter)
    
    def _remove_duplicates(self, tools: List[Dict]) -> List[Dict]:
        """Remove duplicate tools based on name and functionality."""
        seen_names = set()
        unique_tools = []
        
        for tool in tools:
            name = tool.get("name", "")
            if name and name not in seen_names:
                seen_names.add(name)
                unique_tools.append(tool)
                
        return unique_tools
    
    def _calculate_tool_score(self, tool: Dict, scenario: str) -> float:
        """Calculate a relevance score for a tool in a given scenario."""
        # Base score from popularity
        name = tool.get("name", "")
        popularity = self.tool_popularity.get(name, 0)
        score = popularity * 0.5
        
        # Add points for mentioning the scenario in name or description
        name_lower = name.lower()
        description = tool.get("description", "").lower()
        
        if scenario.lower() in name_lower:
            score += 5
            
        if scenario.lower() in description:
            score += 3
            
        # Add points for parameter complexity (more parameters = more versatile)
        parameters = tool.get("parameters", {}).get("properties", {})
        score += len(parameters) * 0.2
        
        return score
    
    def recommend_tools(self, scenario: str, max_tools: int = 40) -> List[Dict]:
        """
        Recommend the most relevant tools for a given development scenario.
        
        Args:
            scenario: The development scenario (e.g., "web", "data", "mobile")
            max_tools: Maximum number of tools to recommend
            
        Returns:
            List of recommended tools
        """
        # Determine relevant categories for this scenario
        scenario_keywords = scenario.lower().split()
        relevant_categories = []
        
        for category in self.tool_categories:
            for keyword in scenario_keywords:
                if keyword in category:
                    relevant_categories.append(category)
                    break
        
        # If no direct category matches, include all categories
        if not relevant_categories:
            relevant_categories = list(self.tool_categories.keys())
            
        # Collect tools from relevant categories
        candidate_tools = []
        for category in relevant_categories:
            candidate_tools.extend(self.tool_categories.get(category, []))
            
        # Remove duplicates
        candidate_tools = self._remove_duplicates(candidate_tools)
        
        # Score and rank tools
        scored_tools = []
        for tool in candidate_tools:
            score = self._calculate_tool_score(tool, scenario)
            scored_tools.append((tool, score))
            
        # Sort by score and take top tools
        top_tools = [tool for tool, score in 
                    sorted(scored_tools, key=lambda x: x[1], reverse=True)[:max_tools]]
        
        return top_tools
    
    def generate_tools_file(self, scenario: str, output_file: str, max_tools: int = 40):
        """
        Generate a file containing recommended tools for a scenario.
        
        Args:
            scenario: The development scenario
            output_file: Path to save the tools
            max_tools: Maximum number of tools to include
        """
        recommended_tools = self.recommend_tools(scenario, max_tools)
        
        # Prepare output format
        output_data = {
            "scenario": scenario,
            "tool_count": len(recommended_tools),
            "tools": recommended_tools
        }
        
        # Save to file
        with open(output_file, 'w') as f:
            json.dump(output_data, f, indent=2)
            
        return output_file
    
    def get_scenario_suggestions(self) -> List[str]:
        """Get suggested development scenarios based on available tools."""
        suggestions = [
            "web_development",
            "data_analysis",
            "machine_learning",
            "mobile_development",
            "devops",
            "security",
            "testing",
            "documentation",
            "database",
            "cloud"
        ]
        
        # Add additional scenarios based on tool categories
        for category in self.tool_categories:
            if category not in ["misc"] and len(self.tool_categories[category]) > 5:
                suggestions.append(f"{category}_development")
                
        return list(set(suggestions))
    
    def generate_all_scenario_files(self, output_dir: str, max_tools: int = 40):
        """
        Generate tool files for all suggested scenarios.
        
        Args:
            output_dir: Directory to save the tools files
            max_tools: Maximum number of tools per scenario
        """
        os.makedirs(output_dir, exist_ok=True)
        
        scenarios = self.get_scenario_suggestions()
        generated_files = {}
        
        for scenario in scenarios:
            output_file = os.path.join(output_dir, f"tools_{scenario}.json")
            self.generate_tools_file(scenario, output_file, max_tools)
            generated_files[scenario] = output_file
            
        return generated_files 