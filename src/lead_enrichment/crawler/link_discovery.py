from __future__ import annotations
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from lead_enrichment.extraction.deduplicator import deduplicate_urls

def discover_links(html: str, base_url: str, domain: str) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    result = []
    allowed = domain.lower().removeprefix("www.")
    for anchor in soup.find_all("a", href=True):
        href = str(anchor["href"]).strip()
        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue
        absolute = urljoin(base_url, href)
        parsed = urlparse(absolute)
        host = parsed.netloc.lower().split(":")[0].removeprefix("www.")
        if parsed.scheme in {"http", "https"} and host == allowed:
            result.append(absolute)
    return deduplicate_urls(result)
