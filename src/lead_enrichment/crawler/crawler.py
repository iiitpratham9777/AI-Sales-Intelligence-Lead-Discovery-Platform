from __future__ import annotations
from lead_enrichment.crawler.link_discovery import discover_links
from lead_enrichment.crawler.page_ranker import rank_urls

def prioritize_links(html: str, base_url: str, domain: str, max_pages: int) -> list[str]:
    links = discover_links(html, base_url, domain)
    return rank_urls(links, max_pages=max_pages)
