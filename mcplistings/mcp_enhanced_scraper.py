import requests
from bs4 import BeautifulSoup
import time
import json
import argparse
import re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin

BASE_URL = "https://www.pulsemcp.com/servers"
OUTPUT_FILE = "mcp_servers_detailed.json"
MAX_WORKERS = 5  # Limit concurrent requests to be polite

def fetch_page(url, params=None):
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    return resp.text

def parse_server_links(html):
    soup = BeautifulSoup(html, "html.parser")
    links = []
    for a in soup.select("a[href^='/servers/']"):
        href = a["href"]
        # filter out non-server listing links (e.g. navigation)
        if href.count("/") == 2:  
            full = urljoin("https://www.pulsemcp.com", href)
            links.append(full)
    return set(links)

def safe_extract_text(soup, selector, default=""):
    """Safely extract text from a CSS selector"""
    element = soup.select_one(selector)
    return element.get_text(strip=True) if element else default

def extract_server_details(url):
    print(f"Extracting details from {url}")
    try:
        html = fetch_page(url)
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
            name = safe_extract_text(soup, selector)
            if name:
                server_data["name"] = name
                break
                
        # Extract description from different possible locations
        description_selectors = ['.prose', '.description', '.content', 'article p']
        for selector in description_selectors:
            description = safe_extract_text(soup, selector)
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
                    
                    for i, tool_name in enumerate(tool_matches):
                        tool_info = {"name": tool_name}
                        if i < len(desc_matches):
                            tool_info["description"] = desc_matches[i]
                        tools.append(tool_info)
        
        server_data['tools'] = tools
        
        time.sleep(0.5)  # be polite
        return server_data
    except Exception as e:
        print(f"Error extracting details from {url}: {e}")
        return {"url": url, "error": str(e)}

def main():
    parser = argparse.ArgumentParser(description='Scrape MCP server details')
    parser.add_argument('--limit', type=int, default=0, help='Limit number of servers to process (0 for all)')
    parser.add_argument('--output', type=str, default=OUTPUT_FILE, help='Output JSON file path')
    args = parser.parse_args()
    
    output_file = args.output
    
    page = 1
    all_links = set()
    
    # First collect all server URLs
    while True:
        print(f"Fetching page {page}…")
        html = fetch_page(BASE_URL, params={"page": page})
        links = parse_server_links(html)
        if not links:
            break
        # if no new links on this page, assume we've reached the end
        new = links - all_links
        if not new:
            break
        all_links.update(new)
        page += 1
        time.sleep(0.5)  # be polite
        
        # If we've reached the limit, stop fetching more pages
        if args.limit > 0 and len(all_links) >= args.limit:
            all_links = set(list(all_links)[:args.limit])
            break
    
    print(f"Found {len(all_links)} server URLs. Now extracting details...")
    
    # Extract details from each server using thread pool
    server_details = []
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        results = list(executor.map(extract_server_details, all_links))
        server_details.extend(results)
    
    # Save to JSON file
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(server_details, f, indent=2)
    
    print(f"Done — extracted details for {len(server_details)} servers. Written to {output_file}.")

if __name__ == "__main__":
    main() 