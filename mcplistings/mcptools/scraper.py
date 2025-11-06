"""
MCP Scraper module for extracting server listings and details from pulsemcp.com
"""

import requests
from bs4 import BeautifulSoup
import time
import json
import re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin

class MCP_Scraper:
    """
    A scraper class for extracting MCP server information from pulsemcp.com
    """
    
    BASE_URL = "https://www.pulsemcp.com/servers"
    MAX_WORKERS = 5  # Limit concurrent requests to be polite
    
    def __init__(self, verbose=True):
        """
        Initialize the MCP scraper
        
        Args:
            verbose (bool): Whether to print progress information
        """
        self.verbose = verbose
        self.all_servers = []
        self.all_server_urls = set()
    
    def log(self, message):
        """Print a log message if verbose mode is on"""
        if self.verbose:
            print(message)
    
    def fetch_page(self, url, params=None):
        """
        Fetch a page from pulsemcp.com
        
        Args:
            url (str): URL to fetch
            params (dict): Optional query parameters
            
        Returns:
            str: HTML content of the page
        """
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        return resp.text
    
    def parse_server_links(self, html):
        """
        Parse server links from HTML
        
        Args:
            html (str): HTML content to parse
            
        Returns:
            set: Set of server URLs
        """
        soup = BeautifulSoup(html, "html.parser")
        links = []
        for a in soup.select("a[href^='/servers/']"):
            href = a["href"]
            # filter out non-server listing links (e.g. navigation)
            if href.count("/") == 2:  
                full = urljoin("https://www.pulsemcp.com", href)
                links.append(full)
        return set(links)
    
    def safe_extract_text(self, soup, selector, default=""):
        """
        Safely extract text from a CSS selector
        
        Args:
            soup (BeautifulSoup): BeautifulSoup object
            selector (str): CSS selector
            default (str): Default value if selector not found
            
        Returns:
            str: Extracted text or default value
        """
        element = soup.select_one(selector)
        return element.get_text(strip=True) if element else default
    
    def extract_server_details(self, url):
        """
        Extract detailed information about a server
        
        Args:
            url (str): Server URL
            
        Returns:
            dict: Server details
        """
        self.log(f"Extracting details from {url}")
        try:
            html = self.fetch_page(url)
            soup = BeautifulSoup(html, "html.parser")
            
            # Extract basic server metadata
            server_id = url.split('/')[-1]
            
            # Extract server details
            server_data = {
                "url": url,
                "id": server_id,
                "name": "",
                "description": "",
                "author": "",
                "repository": "",
                "created_date": "",
                "updated_date": "",
                "tags": [],
                "tools": [],
                "metadata": {}
            }
            
            # Extract name - try different selectors
            for selector in ["h1", ".text-xl", ".text-2xl"]:
                name = self.safe_extract_text(soup, selector)
                if name:
                    server_data["name"] = name
                    break
                    
            # Extract description from different possible locations
            description_selectors = ['.prose', '.description', '.content', 'article p']
            for selector in description_selectors:
                description = self.safe_extract_text(soup, selector)
                if description:
                    server_data["description"] = description
                    break
            
            # Extract metadata like author, repository, etc.
            metadata_pairs = {}
            
            # Look for definition lists
            dl_elements = soup.select('dl')
            for dl in dl_elements:
                dt_elements = dl.select('dt')
                dd_elements = dl.select('dd')
                
                for i, dt in enumerate(dt_elements):
                    if i < len(dd_elements):
                        key = dt.get_text(strip=True).lower().replace(':', '')
                        value = dd_elements[i].get_text(strip=True)
                        metadata_pairs[key] = value
                        
                        # Extract links from dd if they exist
                        links = dd_elements[i].select('a')
                        if links and 'href' in links[0].attrs:
                            metadata_pairs[f"{key}_url"] = links[0]['href']
            
            # Extract common metadata fields
            server_data['author'] = metadata_pairs.get('author', '')
            server_data['repository'] = metadata_pairs.get('repository_url', metadata_pairs.get('github_url', ''))
            server_data['created_date'] = metadata_pairs.get('created', '')
            server_data['updated_date'] = metadata_pairs.get('updated', '')
            
            # Store all metadata
            server_data['metadata'] = metadata_pairs
            
            # Extract tags - try different selectors
            tag_selectors = ['.badge', '.tag', '.chip', '.label']
            for selector in tag_selectors:
                tags = soup.select(selector)
                if tags:
                    server_data['tags'] = [tag.get_text(strip=True) for tag in tags]
                    break
            
            # Try to extract tools
            tool_sections = soup.select('.prose h2, .prose h3')
            tools = []
            
            for section in tool_sections:
                text = section.get_text(strip=True).lower()
                if 'tool' in text or 'function' in text or 'action' in text or 'command' in text:
                    # Look for tool descriptions in code blocks after this heading
                    code_blocks = section.find_next_siblings('pre')
                    for block in code_blocks:
                        code_text = block.get_text(strip=True)
                        # Basic regex to extract tool names and descriptions
                        tool_matches = re.findall(r'"name"\s*:\s*"([^"]+)"', code_text)
                        desc_matches = re.findall(r'"description"\s*:\s*"([^"]+)"', code_text)
                        param_matches = re.findall(r'"parameters"\s*:\s*(\{[^}]+\})', code_text)
                        
                        for i, tool_name in enumerate(tool_matches):
                            tool_info = {"name": tool_name}
                            if i < len(desc_matches):
                                tool_info["description"] = desc_matches[i]
                            if i < len(param_matches):
                                tool_info["parameters"] = param_matches[i]
                            tools.append(tool_info)
            
            server_data['tools'] = tools
            
            time.sleep(0.5)  # be polite
            return server_data
        except Exception as e:
            self.log(f"Error extracting details from {url}: {e}")
            return {"url": url, "error": str(e)}
    
    def get_server_urls(self, limit=0):
        """
        Get all server URLs from pulsemcp.com
        
        Args:
            limit (int): Limit the number of servers to retrieve (0 for all)
            
        Returns:
            set: Set of server URLs
        """
        page = 1
        all_links = set()
        
        while True:
            self.log(f"Fetching page {page}…")
            html = self.fetch_page(self.BASE_URL, params={"page": page})
            links = self.parse_server_links(html)
            if not links:
                break
            
            # If no new links on this page, assume we've reached the end
            new = links - all_links
            if not new:
                break
                
            all_links.update(new)
            page += 1
            time.sleep(0.5)  # be polite
            
            # If we've reached the limit, stop fetching more pages
            if limit > 0 and len(all_links) >= limit:
                all_links = set(list(all_links)[:limit])
                break
        
        self.all_server_urls = all_links
        self.log(f"Found {len(all_links)} server URLs")
        return all_links
    
    def get_server_details(self, urls=None, limit=0):
        """
        Get detailed information about MCP servers
        
        Args:
            urls (set): Set of server URLs (if None, will fetch all URLs)
            limit (int): Limit the number of servers to process (0 for all)
            
        Returns:
            list: List of server details
        """
        # If no URLs provided, get all URLs
        if urls is None:
            urls = self.get_server_urls(limit=limit)
        elif limit > 0:
            urls = set(list(urls)[:limit])
        
        self.log(f"Extracting details for {len(urls)} servers...")
        
        # Extract details from each server using thread pool
        server_details = []
        with ThreadPoolExecutor(max_workers=self.MAX_WORKERS) as executor:
            results = list(executor.map(self.extract_server_details, urls))
            server_details.extend(results)
        
        self.all_servers = server_details
        self.log(f"Extracted details for {len(server_details)} servers")
        return server_details
    
    def save_urls_to_file(self, filepath="mcp_servers.txt"):
        """
        Save server URLs to a text file
        
        Args:
            filepath (str): Output file path
        """
        if not self.all_server_urls:
            self.get_server_urls()
            
        with open(filepath, "w") as f:
            for url in sorted(self.all_server_urls):
                f.write(url + "\n")
        
        self.log(f"Saved {len(self.all_server_urls)} server URLs to {filepath}")
    
    def save_details_to_file(self, filepath="mcp_servers_detailed.json"):
        """
        Save server details to a JSON file
        
        Args:
            filepath (str): Output file path
        """
        if not self.all_servers:
            self.get_server_details()
            
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.all_servers, f, indent=2)
        
        self.log(f"Saved details for {len(self.all_servers)} servers to {filepath}") 