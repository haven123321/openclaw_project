"""openclaw - a minimal web crawler."""
import re
import urllib.request
from urllib.parse import urljoin, urlparse


def fetch_page(url):
    with urllib.request.urlopen(url, timeout=10) as resp:
        return resp.read().decode("utf-8", errors="replace")


def extract_links(html, base_url):
    hrefs = re.findall(r'<a[^>]+href=["\']([^"\']+)["\']', html, re.IGNORECASE)
    links = []
    for href in hrefs:
        if href.startswith(("javascript:", "mailto:", "#")):
            continue
        links.append(urljoin(base_url, href))
    return links


def is_same_domain(url, base_url):
    return urlparse(url).netloc == urlparse(base_url).netloc


def crawl(start_url, max_pages=10):
    visited = set()
    queue = [start_url]
    results = []

    while queue and len(visited) < max_pages:
        url = queue.pop(0)
        if url in visited:
            continue
        visited.add(url)
        try:
            html = fetch_page(url)
            results.append(url)
            links = extract_links(html, url)
            if links:
                # TODO: filter to same-domain links before extending the queue
                queue.extend(links)
        except Exception:
            pass

    return results


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python openclaw.py <url> [max_pages]")
        sys.exit(1)

    start = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    for page in crawl(start, limit):
        print(page)
