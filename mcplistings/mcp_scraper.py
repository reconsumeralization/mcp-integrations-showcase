import requests
from bs4 import BeautifulSoup
import time

BASE_URL = "https://www.pulsemcp.com/servers"
OUTPUT_FILE = "mcp_servers.txt"

def fetch_page(page: int):
    params = {"page": page}
    resp = requests.get(BASE_URL, params=params, timeout=10)
    resp.raise_for_status()
    return resp.text

def parse_server_links(html: str):
    soup = BeautifulSoup(html, "html.parser")
    links = []
    for a in soup.select("a[href^='/servers/']"):
        href = a["href"]
        # filter out non-server listing links (e.g. navigation)
        if href.count("/") == 2:  
            full = "https://www.pulsemcp.com" + href
            links.append(full)
    return set(links)

def main():
    page = 1
    all_links = set()
    while True:
        print(f"Fetching page {page}…")
        html = fetch_page(page)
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

    with open(OUTPUT_FILE, "w") as f:
        for url in sorted(all_links):
            f.write(url + "\n")

    print(f"Done — found {len(all_links)} servers. Written to {OUTPUT_FILE}.")

if __name__ == "__main__":
    main() 