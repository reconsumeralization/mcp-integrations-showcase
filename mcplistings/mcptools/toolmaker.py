"""
MCP ToolMaker module for creating Cursor-compatible MCP tools
"""

import json
import os
import re
from collections import defaultdict

class MCP_ToolMaker:
    """
    A class for creating Cursor-compatible MCP tools from scraped data
    """
    
    def __init__(self, data=None, verbose=True):
        """
        Initialize the tool maker
        
        Args:
            data (list): List of server data dictionaries
            verbose (bool): Whether to print progress information
        """
        self.verbose = verbose
        self.data = data or []
        self.all_tools = []
        self.top_tools = []
        self.tool_categories = {
            'Search': ['search', 'find', 'query', 'lookup', 'browse'],
            'File Operation': ['file', 'read', 'write', 'create', 'delete', 'move', 'rename'],
            'Database': ['database', 'sql', 'query', 'mysql', 'postgres', 'mongodb', 'redis'],
            'Web': ['http', 'request', 'fetch', 'api', 'browser', 'puppeteer', 'playwright'],
            'Code': ['code', 'compile', 'execute', 'run', 'debug', 'format', 'lint'],
            'Analysis': ['analyze', 'calculate', 'compute', 'evaluate', 'assess'],
            'Content Generation': ['generate', 'create', 'write', 'design', 'compose'],
            'Communication': ['email', 'message', 'chat', 'send', 'receive', 'slack'],
            'AI': ['ai', 'ml', 'model', 'predict', 'classify', 'gpt', 'openai', 'anthropic'],
            'Utility': ['utility', 'helper', 'tool', 'function', 'service']
        }
    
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
    
    def extract_all_tools(self):
        """
        Extract all tools from server data
        
        Returns:
            list: List of all tool dictionaries
        """
        self.log("Extracting all tools...")
        all_tools = []
        
        for server in self.data:
            server_id = server.get('id', '')
            server_name = server.get('name', '')
            server_url = server.get('url', '')
            server_description = server.get('description', '')
            
            tools = server.get('tools', [])
            for tool in tools:
                # Add server information to each tool
                enriched_tool = tool.copy()
                enriched_tool['server_id'] = server_id
                enriched_tool['server_name'] = server_name
                enriched_tool['server_url'] = server_url
                enriched_tool['server_description'] = server_description
                
                all_tools.append(enriched_tool)
        
        self.all_tools = all_tools
        self.log(f"Extracted {len(all_tools)} tools from {len(self.data)} servers")
        return all_tools
    
    def categorize_tool(self, tool):
        """
        Categorize a tool based on its name and description
        
        Args:
            tool (dict): Tool dictionary
            
        Returns:
            str: Category name
        """
        name = tool.get('name', '').lower()
        description = tool.get('description', '').lower()
        
        # Try to categorize by name and description
        text = f"{name} {description}"
        
        for category, keywords in self.tool_categories.items():
            for keyword in keywords:
                if keyword in text:
                    return category
        
        # Default to 'Utility' if no category matched
        return 'Utility'
    
    def deduplicate_tools(self):
        """
        Remove duplicate tools based on name and functionality
        
        Returns:
            list: List of deduplicated tools
        """
        if not self.all_tools:
            self.extract_all_tools()
            
        self.log("Deduplicating tools...")
        
        # Group tools by name
        tool_groups = defaultdict(list)
        for tool in self.all_tools:
            name = tool.get('name', '').strip().lower()
            if name:
                tool_groups[name].append(tool)
        
        # Select the best tool from each group
        deduplicated_tools = []
        for name, tools in tool_groups.items():
            # Score tools by description length and existence of parameters
            scored_tools = []
            for tool in tools:
                score = 0
                description = tool.get('description', '')
                parameters = tool.get('parameters', '')
                
                if description:
                    score += len(description) * 0.1  # More detailed descriptions are better
                if parameters:
                    score += 10  # Tools with parameters are preferred
                
                scored_tools.append((tool, score))
            
            # Get the highest-scoring tool from each group
            scored_tools.sort(key=lambda x: x[1], reverse=True)
            deduplicated_tools.append(scored_tools[0][0])
        
        self.log(f"Deduplicated to {len(deduplicated_tools)} unique tools")
        return deduplicated_tools
    
    def select_top_tools(self, count=40):
        """
        Select the top tools based on usefulness and category distribution
        
        Args:
            count (int): Number of tools to select
            
        Returns:
            list: List of top tools
        """
        if not self.all_tools:
            self.extract_all_tools()
            
        deduplicated_tools = self.deduplicate_tools()
        
        self.log(f"Selecting top {count} tools...")
        
        # Categorize all tools
        categorized_tools = defaultdict(list)
        for tool in deduplicated_tools:
            category = self.categorize_tool(tool)
            categorized_tools[category].append(tool)
        
        # Calculate how many tools to take from each category
        total_categories = len(categorized_tools)
        tools_per_category = max(1, count // total_categories)
        
        # Select tools from each category
        selected_tools = []
        remaining_count = count
        
        # First pass: take tools_per_category from each category
        for category, tools in categorized_tools.items():
            # Sort tools by description length as a proxy for quality
            tools.sort(key=lambda x: len(x.get('description', '')), reverse=True)
            
            # Take tools_per_category or all available if less
            take_count = min(tools_per_category, len(tools), remaining_count)
            selected_tools.extend(tools[:take_count])
            remaining_count -= take_count
        
        # Second pass: if we still have remaining slots, fill with highest quality remaining tools
        if remaining_count > 0:
            remaining_tools = []
            for category, tools in categorized_tools.items():
                taken = min(tools_per_category, len(tools))
                remaining_tools.extend(tools[taken:])
            
            # Sort remaining tools by description length
            remaining_tools.sort(key=lambda x: len(x.get('description', '')), reverse=True)
            selected_tools.extend(remaining_tools[:remaining_count])
        
        # Ensure we don't exceed the requested count
        selected_tools = selected_tools[:count]
        
        # Add ranking and normalize
        for i, tool in enumerate(selected_tools):
            tool['rank'] = i + 1
            
            # Ensure name, description, and parameters are valid
            if 'name' not in tool or not tool['name']:
                tool['name'] = f"unnamed_tool_{i}"
            
            if 'description' not in tool or not tool['description']:
                tool['description'] = f"Tool from {tool.get('server_name', 'unknown server')}"
            
            if 'parameters' not in tool or not tool['parameters']:
                tool['parameters'] = {}
        
        self.top_tools = selected_tools
        self.log(f"Selected {len(selected_tools)} top tools")
        return selected_tools
    
    def format_tool_for_cursor(self, tool):
        """
        Format a tool in Cursor-compatible format
        
        Args:
            tool (dict): Tool dictionary
            
        Returns:
            dict: Formatted tool
        """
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
        
        return cursor_tool
    
    def generate_cursor_tools_file(self, output_filepath="cursor_mcp_tools.json", count=40):
        """
        Generate a Cursor-compatible tools file
        
        Args:
            output_filepath (str): Path to the output file
            count (int): Number of tools to include
            
        Returns:
            str: Path to the generated file
        """
        if not self.top_tools or len(self.top_tools) < count:
            self.select_top_tools(count=count)
            
        self.log(f"Generating Cursor tools file with {count} tools...")
        
        # Format tools for Cursor
        cursor_tools = []
        for tool in self.top_tools:
            cursor_tools.append(self.format_tool_for_cursor(tool))
        
        # Create the tools file content
        tools_file = {
            "schemaVersion": 1,
            "description": "MCP Tools for Cursor",
            "tools": cursor_tools
        }
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(output_filepath) or '.', exist_ok=True)
        
        # Write to file
        with open(output_filepath, 'w', encoding='utf-8') as f:
            json.dump(tools_file, f, indent=2)
        
        self.log(f"Generated Cursor tools file: {output_filepath}")
        return output_filepath
    
    def generate_tools_report(self, output_filepath="mcp_tools_report.md", count=40):
        """
        Generate a Markdown report of the top tools
        
        Args:
            output_filepath (str): Path to the output file
            count (int): Number of tools to include
            
        Returns:
            str: Path to the generated report
        """
        if not self.top_tools or len(self.top_tools) < count:
            self.select_top_tools(count=count)
            
        self.log(f"Generating tools report with {count} tools...")
        
        # Categorize tools
        categorized_tools = defaultdict(list)
        for tool in self.top_tools:
            category = self.categorize_tool(tool)
            categorized_tools[category].append(tool)
        
        # Create the report
        report = """# MCP Tools Report
        
This report contains the top MCP tools that can be used with Cursor.

## Tools by Category
"""
        
        # Add tools by category
        for category, tools in sorted(categorized_tools.items()):
            report += f"\n### {category}\n\n"
            
            for tool in tools:
                name = tool.get('name', '')
                description = tool.get('description', '')
                server_name = tool.get('server_name', '')
                server_url = tool.get('server_url', '')
                
                report += f"#### {name}\n"
                report += f"- **Description:** {description}\n"
                report += f"- **Server:** [{server_name}]({server_url})\n\n"
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(output_filepath) or '.', exist_ok=True)
        
        # Write to file
        with open(output_filepath, 'w', encoding='utf-8') as f:
            f.write(report)
        
        self.log(f"Generated tools report: {output_filepath}")
        return output_filepath 