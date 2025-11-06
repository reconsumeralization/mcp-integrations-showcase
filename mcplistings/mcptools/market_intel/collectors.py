"""
Data Collectors for MCP Market Intelligence.
"""

import os
import json
import logging
import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

class MCPEcosystemCollector:
    """
    Collects data about MCP servers from pulsemcp.com.
    """
    
    def __init__(self, output_dir="./data", verbose=False):
        """
        Initialize the MCP ecosystem data collector.
        
        Args:
            output_dir (str): Directory to save collected data
            verbose (bool): Whether to print progress information
        """
        self.output_dir = output_dir
        self.verbose = verbose
        self.base_url = "https://pulsemcp.com"
        
        # Create output directory if it doesn't exist
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    
    def collect_ecosystem_data(self, max_servers=None):
        """
        Collect data about MCP servers.
        
        Args:
            max_servers (int, optional): Maximum number of servers to collect
            
        Returns:
            dict: Collected server data
        """
        if self.verbose:
            print("Collecting MCP ecosystem data...")
        
        servers_data = []
        
        try:
            # Get server URLs
            server_urls = self._get_server_urls()
            
            if max_servers:
                server_urls = server_urls[:max_servers]
            
            # Get server details
            servers_data = self._get_server_details(server_urls)
            
            # Save data
            data = {
                "servers": servers_data,
                "timestamp": datetime.now().isoformat(),
                "total_servers": len(servers_data)
            }
            
            self._save_data(data, "mcp_ecosystem_data.json")
            
            if self.verbose:
                print(f"Collected data for {len(servers_data)} MCP servers")
            
            return data
            
        except Exception as e:
            logger.error(f"Error collecting MCP ecosystem data: {e}")
            return {"servers": [], "timestamp": datetime.now().isoformat(), "total_servers": 0}
    
    def _get_server_urls(self):
        """
        Get URLs of all MCP servers.
        
        Returns:
            list: List of server URLs
        """
        if self.verbose:
            print("Getting MCP server URLs...")
        
        server_urls = []
        page = 1
        
        while True:
            url = f"{self.base_url}/servers?page={page}"
            
            try:
                response = requests.get(url)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.text, 'html.parser')
                server_cards = soup.select('.server-card a')
                
                if not server_cards:
                    break
                
                for card in server_cards:
                    server_url = self.base_url + card['href']
                    server_urls.append(server_url)
                
                if self.verbose:
                    print(f"Found {len(server_cards)} servers on page {page}")
                
                page += 1
                
            except Exception as e:
                logger.error(f"Error fetching server URLs for page {page}: {e}")
                break
        
        return server_urls
    
    def _get_server_details(self, server_urls):
        """
        Get details for each server.
        
        Args:
            server_urls (list): List of server URLs
            
        Returns:
            list: List of server details
        """
        if self.verbose:
            print(f"Getting details for {len(server_urls)} servers...")
        
        servers_data = []
        
        with ThreadPoolExecutor(max_workers=5) as executor:
            servers_data = list(executor.map(self._extract_server_details, server_urls))
        
        # Filter out None values
        servers_data = [server for server in servers_data if server]
        
        return servers_data
    
    def _extract_server_details(self, url):
        """
        Extract details from a server page.
        
        Args:
            url (str): Server URL
            
        Returns:
            dict: Server details
        """
        try:
            response = requests.get(url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            server_data = {
                "url": url,
                "id": url.split('/')[-1],
                "name": soup.select_one('h1.text-2xl').text.strip() if soup.select_one('h1.text-2xl') else "",
                "description": soup.select_one('.server-description').text.strip() if soup.select_one('.server-description') else "",
                "author": soup.select_one('.server-author').text.strip() if soup.select_one('.server-author') else "",
                "tags": [tag.text.strip() for tag in soup.select('.server-tags .tag')],
                "date_added": soup.select_one('.server-date').text.strip() if soup.select_one('.server-date') else "",
                "stars": len(soup.select('.server-stars .star-filled')) if soup.select('.server-stars') else 0,
                "collected_at": datetime.now().isoformat()
            }
            
            return server_data
            
        except Exception as e:
            logger.error(f"Error extracting details for server {url}: {e}")
            return None
    
    def _save_data(self, data, filename):
        """
        Save collected data to a JSON file.
        
        Args:
            data (dict): Data to save
            filename (str): Output filename
        """
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
            
            if self.verbose:
                print(f"Saved data to {filepath}")
                
        except Exception as e:
            logger.error(f"Error saving data to {filepath}: {e}")


class ProductHuntCollector:
    """
    Collects data about AI tools from Product Hunt.
    """
    
    def __init__(self, api_key=None, output_dir="./data", verbose=False):
        """
        Initialize the Product Hunt data collector.
        
        Args:
            api_key (str, optional): Product Hunt API key
            output_dir (str): Directory to save collected data
            verbose (bool): Whether to print progress information
        """
        self.api_key = api_key
        self.output_dir = output_dir
        self.verbose = verbose
        self.base_url = "https://api.producthunt.com/v2/api/graphql"
        
        # Create output directory if it doesn't exist
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    
    def collect_ai_tools_data(self, max_tools=100):
        """
        Collect data about AI tools from Product Hunt.
        
        Args:
            max_tools (int): Maximum number of tools to collect
            
        Returns:
            dict: Collected tools data
        """
        if self.verbose:
            print("Collecting AI tools data from Product Hunt...")
        
        tools_data = []
        
        if self.api_key:
            # Use Product Hunt API
            tools_data = self._get_tools_from_api(max_tools)
        else:
            # Fallback to web scraping
            if self.verbose:
                print("No API key provided, falling back to web scraping")
            tools_data = self._get_tools_from_web(max_tools)
        
        # Save data
        data = {
            "tools": tools_data,
            "timestamp": datetime.now().isoformat(),
            "total_tools": len(tools_data)
        }
        
        self._save_data(data, "product_hunt_ai_tools.json")
        
        if self.verbose:
            print(f"Collected data for {len(tools_data)} AI tools")
        
        return data
    
    def _get_tools_from_api(self, max_tools):
        """
        Get AI tools using the Product Hunt API.
        
        Args:
            max_tools (int): Maximum number of tools to collect
            
        Returns:
            list: List of tool data
        """
        tools_data = []
        
        try:
            query = """
            {
              posts(first: %d, topic: "ARTIFICIAL_INTELLIGENCE") {
                edges {
                  node {
                    id
                    name
                    description
                    tagline
                    url
                    votesCount
                    commentsCount
                    createdAt
                    website
                    topics {
                      edges {
                        node {
                          name
                        }
                      }
                    }
                  }
                }
              }
            }
            """ % min(max_tools, 100)  # API limit is 100 per request
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
            
            response = requests.post(
                self.base_url,
                json={"query": query},
                headers=headers
            )
            response.raise_for_status()
            
            data = response.json()
            posts = data.get("data", {}).get("posts", {}).get("edges", [])
            
            for post in posts:
                node = post.get("node", {})
                
                tool_data = {
                    "id": node.get("id"),
                    "name": node.get("name"),
                    "description": node.get("description"),
                    "tagline": node.get("tagline"),
                    "url": node.get("url"),
                    "votes": node.get("votesCount"),
                    "comments": node.get("commentsCount"),
                    "created_at": node.get("createdAt"),
                    "website": node.get("website"),
                    "topics": [topic.get("node", {}).get("name") for topic in node.get("topics", {}).get("edges", [])],
                    "collected_at": datetime.now().isoformat()
                }
                
                tools_data.append(tool_data)
            
        except Exception as e:
            logger.error(f"Error getting tools from Product Hunt API: {e}")
        
        return tools_data
    
    def _get_tools_from_web(self, max_tools):
        """
        Get AI tools by scraping the Product Hunt website.
        
        Args:
            max_tools (int): Maximum number of tools to collect
            
        Returns:
            list: List of tool data
        """
        tools_data = []
        page = 1
        
        while len(tools_data) < max_tools:
            try:
                url = f"https://www.producthunt.com/topics/artificial-intelligence?page={page}"
                
                headers = {
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
                }
                
                response = requests.get(url, headers=headers)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.text, 'html.parser')
                product_items = soup.select('.product-item')
                
                if not product_items:
                    break
                
                for item in product_items:
                    if len(tools_data) >= max_tools:
                        break
                    
                    name_elem = item.select_one('.product-name')
                    desc_elem = item.select_one('.product-description')
                    
                    tool_data = {
                        "name": name_elem.text.strip() if name_elem else "",
                        "description": desc_elem.text.strip() if desc_elem else "",
                        "url": "https://www.producthunt.com" + item.select_one('a')['href'] if item.select_one('a') else "",
                        "collected_at": datetime.now().isoformat()
                    }
                    
                    tools_data.append(tool_data)
                
                page += 1
                
                # Respect rate limits
                time.sleep(2)
                
            except Exception as e:
                logger.error(f"Error getting tools from Product Hunt website: {e}")
                break
        
        return tools_data
    
    def _save_data(self, data, filename):
        """
        Save collected data to a JSON file.
        
        Args:
            data (dict): Data to save
            filename (str): Output filename
        """
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
            
            if self.verbose:
                print(f"Saved data to {filepath}")
                
        except Exception as e:
            logger.error(f"Error saving data to {filepath}: {e}")


class RealTimeDataCollector:
    """
    Collects real-time data from various sources for market intelligence.
    """
    
    def __init__(self, github_token=None, twitter_token=None, output_dir="./data", verbose=False):
        """
        Initialize the real-time data collector.
        
        Args:
            github_token (str, optional): GitHub API token
            twitter_token (str, optional): Twitter API token
            output_dir (str): Directory to save collected data
            verbose (bool): Whether to print progress information
        """
        self.github_token = github_token
        self.twitter_token = twitter_token
        self.output_dir = output_dir
        self.verbose = verbose
        
        # Create output directory if it doesn't exist
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    
    def collect_github_data(self, query="mcp protocol", max_repos=50):
        """
        Collect GitHub data related to MCP.
        
        Args:
            query (str): Search query
            max_repos (int): Maximum number of repositories to collect
            
        Returns:
            dict: Collected GitHub data
        """
        if self.verbose:
            print(f"Collecting GitHub data for query: {query}")
        
        repos_data = []
        
        try:
            url = f"https://api.github.com/search/repositories?q={query}&sort=stars&order=desc&per_page={max_repos}"
            
            headers = {}
            if self.github_token:
                headers["Authorization"] = f"token {self.github_token}"
            
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            repos = data.get("items", [])
            
            for repo in repos:
                repo_data = {
                    "id": repo.get("id"),
                    "name": repo.get("name"),
                    "full_name": repo.get("full_name"),
                    "description": repo.get("description"),
                    "url": repo.get("html_url"),
                    "stars": repo.get("stargazers_count"),
                    "forks": repo.get("forks_count"),
                    "watchers": repo.get("watchers_count"),
                    "language": repo.get("language"),
                    "created_at": repo.get("created_at"),
                    "updated_at": repo.get("updated_at"),
                    "collected_at": datetime.now().isoformat()
                }
                
                repos_data.append(repo_data)
            
            # Save data
            data = {
                "repos": repos_data,
                "timestamp": datetime.now().isoformat(),
                "total_repos": len(repos_data),
                "query": query
            }
            
            self._save_data(data, "github_activity.json")
            
            if self.verbose:
                print(f"Collected data for {len(repos_data)} GitHub repositories")
            
            return data
            
        except Exception as e:
            logger.error(f"Error collecting GitHub data: {e}")
            return {"repos": [], "timestamp": datetime.now().isoformat(), "total_repos": 0, "query": query}
    
    def collect_twitter_data(self, query="mcp protocol", max_tweets=100):
        """
        Collect Twitter data related to MCP.
        
        Args:
            query (str): Search query
            max_tweets (int): Maximum number of tweets to collect
            
        Returns:
            dict: Collected Twitter data
        """
        if not self.twitter_token:
            if self.verbose:
                print("No Twitter API token provided, skipping Twitter data collection")
            return {"tweets": [], "timestamp": datetime.now().isoformat(), "total_tweets": 0, "query": query}
        
        if self.verbose:
            print(f"Collecting Twitter data for query: {query}")
        
        tweets_data = []
        
        try:
            url = "https://api.twitter.com/2/tweets/search/recent"
            
            headers = {
                "Authorization": f"Bearer {self.twitter_token}"
            }
            
            params = {
                "query": query,
                "max_results": min(max_tweets, 100),  # API limit
                "tweet.fields": "created_at,public_metrics,author_id"
            }
            
            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            tweets = data.get("data", [])
            
            for tweet in tweets:
                tweet_data = {
                    "id": tweet.get("id"),
                    "text": tweet.get("text"),
                    "author_id": tweet.get("author_id"),
                    "created_at": tweet.get("created_at"),
                    "retweet_count": tweet.get("public_metrics", {}).get("retweet_count", 0),
                    "reply_count": tweet.get("public_metrics", {}).get("reply_count", 0),
                    "like_count": tweet.get("public_metrics", {}).get("like_count", 0),
                    "quote_count": tweet.get("public_metrics", {}).get("quote_count", 0),
                    "collected_at": datetime.now().isoformat()
                }
                
                tweets_data.append(tweet_data)
            
            # Save data
            data = {
                "tweets": tweets_data,
                "timestamp": datetime.now().isoformat(),
                "total_tweets": len(tweets_data),
                "query": query
            }
            
            self._save_data(data, "twitter_mentions.json")
            
            if self.verbose:
                print(f"Collected data for {len(tweets_data)} tweets")
            
            return data
            
        except Exception as e:
            logger.error(f"Error collecting Twitter data: {e}")
            return {"tweets": [], "timestamp": datetime.now().isoformat(), "total_tweets": 0, "query": query}
    
    def collect_hackernews_data(self, query="mcp protocol", max_items=50):
        """
        Collect Hacker News data related to MCP.
        
        Args:
            query (str): Search query
            max_items (int): Maximum number of items to collect
            
        Returns:
            dict: Collected Hacker News data
        """
        if self.verbose:
            print(f"Collecting Hacker News data for query: {query}")
        
        items_data = []
        
        try:
            # HN Search API
            url = f"https://hn.algolia.com/api/v1/search?query={query}&tags=story&hitsPerPage={max_items}"
            
            response = requests.get(url)
            response.raise_for_status()
            
            data = response.json()
            hits = data.get("hits", [])
            
            for hit in hits:
                item_data = {
                    "id": hit.get("objectID"),
                    "title": hit.get("title"),
                    "url": hit.get("url"),
                    "points": hit.get("points"),
                    "num_comments": hit.get("num_comments"),
                    "author": hit.get("author"),
                    "created_at": hit.get("created_at"),
                    "collected_at": datetime.now().isoformat()
                }
                
                items_data.append(item_data)
            
            # Save data
            data = {
                "items": items_data,
                "timestamp": datetime.now().isoformat(),
                "total_items": len(items_data),
                "query": query
            }
            
            self._save_data(data, "hackernews_discussions.json")
            
            if self.verbose:
                print(f"Collected data for {len(items_data)} Hacker News items")
            
            return data
            
        except Exception as e:
            logger.error(f"Error collecting Hacker News data: {e}")
            return {"items": [], "timestamp": datetime.now().isoformat(), "total_items": 0, "query": query}
    
    def _save_data(self, data, filename):
        """
        Save collected data to a JSON file.
        
        Args:
            data (dict): Data to save
            filename (str): Output filename
        """
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
            
            if self.verbose:
                print(f"Saved data to {filepath}")
                
        except Exception as e:
            logger.error(f"Error saving data to {filepath}: {e}") 