import json
import re
from collections import Counter, defaultdict
from datetime import datetime
import argparse

def load_data(input_file):
    with open(input_file, 'r', encoding='utf-8') as f:
        return json.load(f)

def analyze_tags(data):
    # Collect all tags
    all_tags = []
    for server in data:
        all_tags.extend(server.get('tags', []))
    
    # Count tags
    tag_counts = Counter(all_tags)
    
    # Return top 20 tags
    return tag_counts.most_common(20)

def analyze_authors(data):
    # Count authors
    authors = Counter()
    for server in data:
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
    return authors.most_common(15)

def analyze_server_ids(data):
    # Analyze patterns in server IDs
    prefixes = Counter()
    
    for server in data:
        server_id = server.get('id', '')
        if server_id:
            parts = server_id.split('-')
            if parts:
                prefix = parts[0]
                prefixes[prefix] += 1
    
    return prefixes.most_common(15)

def extract_technologies(data):
    # Keywords to look for in descriptions, names and IDs
    tech_keywords = [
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
    
    tech_regex = r'\b(' + '|'.join(tech_keywords) + r')\b'
    pattern = re.compile(tech_regex, re.IGNORECASE)
    
    # Count technologies
    tech_counts = Counter()
    
    for server in data:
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
    return tech_counts.most_common(20)

def analyze_tools(data):
    # Analyze tools provided by servers
    tool_counts = Counter()
    servers_with_tools = 0
    
    for server in data:
        tools = server.get('tools', [])
        if tools:
            servers_with_tools += 1
            for tool in tools:
                tool_name = tool.get('name', '')
                if tool_name:
                    tool_counts[tool_name] += 1
    
    return tool_counts.most_common(15), servers_with_tools

def categorize_servers(data):
    # Categorize servers based on patterns in their names, ids, and descriptions
    categories = {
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
    
    # Initialize counters for each category
    category_counts = {category: 0 for category in categories}
    
    for server in data:
        name = server.get('name', '').lower()
        desc = server.get('description', '').lower()
        server_id = server.get('id', '').lower()
        
        # Combine text for categorization
        text = f"{name} {desc} {server_id}"
        
        # Check each category's keywords
        for category, keywords in categories.items():
            for keyword in keywords:
                if keyword in text:
                    category_counts[category] += 1
                    break
    
    # Sort by count and return
    return sorted(category_counts.items(), key=lambda x: x[1], reverse=True)

def generate_report(args, data, tag_data, author_data, tech_data, server_id_data, tool_data, servers_with_tools, category_data):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    report = f"""# MCP Servers Analysis Report
*Generated on: {timestamp}*

## Overview
- Total servers analyzed: {len(data)}
- Servers with tools: {servers_with_tools} ({round(servers_with_tools/len(data)*100, 2)}%)

## Server Categories
| Category | Count |
|----------|-------|
"""
    
    for category, count in category_data:
        if count > 0:
            report += f"| {category} | {count} |\n"
    
    if tag_data:
        report += """
## Top Tags
| Tag | Count |
|-----|-------|
"""
        
        for tag, count in tag_data:
            report += f"| {tag} | {count} |\n"
    
    report += """
## Top Authors
| Author | Server Count |
|--------|-------------|
"""
    
    for author, count in author_data:
        report += f"| {author} | {count} |\n"
    
    report += """
## Common Server ID Prefixes
| Prefix | Count |
|--------|-------|
"""
    
    for prefix, count in server_id_data:
        report += f"| {prefix} | {count} |\n"
    
    report += """
## Top Technologies Mentioned
| Technology | Mentions |
|------------|----------|
"""
    
    for tech, count in tech_data:
        report += f"| {tech} | {count} |\n"
    
    # Check if we have any tool data before adding section
    tool_list = tool_data[0] if tool_data and len(tool_data) > 0 else []
    if tool_list:
        report += """
## Common Tools Provided
| Tool Name | Count |
|-----------|-------|
"""
        
        for tool, count in tool_list:
            report += f"| {tool} | {count} |\n"
    
    # Add some interesting servers
    report += """
## Sample Servers
"""
    
    # Get most interesting servers - with descriptions and tools
    interesting_servers = []
    for server in data:
        score = 0
        if server.get('description', ''):
            score += 2
        if server.get('tools', []):
            score += 3
        if server.get('tags', []):
            score += len(server.get('tags', []))
        if server.get('author', ''):
            score += 1
        
        interesting_servers.append((server, score))
    
    # Sort by interestingness score
    interesting_servers.sort(key=lambda x: x[1], reverse=True)
    
    # Add top 5 most interesting servers
    for i, (server, score) in enumerate(interesting_servers[:5], 1):
        name = server.get('name', 'Unnamed Server')
        url = server.get('url', '')
        desc = server.get('description', 'No description available')
        author = server.get('author', 'Unknown')
        tags = ', '.join(server.get('tags', []))
        
        report += f"""
### {i}. {name}
- URL: {url}
- Author: {author}
- Tags: {tags}
- Description: {desc[:200]}{'...' if len(desc) > 200 else ''}
"""
        
        # If server has tools, list them
        tools = server.get('tools', [])
        if tools:
            report += "- Tools:\n"
            for tool in tools[:3]:  # Show max 3 tools
                tool_name = tool.get('name', '')
                if tool_name:
                    report += f"  - {tool_name}\n"
            
            if len(tools) > 3:
                report += f"  - Plus {len(tools) - 3} more tools\n"
    
    # Write the report to a file
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"Analysis report generated: {args.output}")

def main():
    parser = argparse.ArgumentParser(description='Analyze MCP server data')
    parser.add_argument('--input', type=str, default="mcp_servers_detailed.json", help='Input JSON file path')
    parser.add_argument('--output', type=str, default="mcp_analysis_report.md", help='Output report file path')
    args = parser.parse_args()
    
    print("Loading data...")
    data = load_data(args.input)
    
    print("Analyzing tags...")
    tag_data = analyze_tags(data)
    
    print("Analyzing authors...")
    author_data = analyze_authors(data)
    
    print("Analyzing server IDs...")
    server_id_data = analyze_server_ids(data)
    
    print("Extracting technologies...")
    tech_data = extract_technologies(data)
    
    print("Analyzing tools...")
    tool_data, servers_with_tools = analyze_tools(data)
    
    print("Categorizing servers...")
    category_data = categorize_servers(data)
    
    print("Generating report...")
    generate_report(args, data, tag_data, author_data, tech_data, server_id_data, tool_data, servers_with_tools, category_data)
    
    print("Analysis complete!")

if __name__ == "__main__":
    main() 