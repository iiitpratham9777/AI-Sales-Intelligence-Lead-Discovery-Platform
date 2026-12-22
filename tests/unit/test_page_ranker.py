from lead_enrichment.crawler.page_ranker import score_url, rank_urls

def test_about_scores_high():
    assert score_url("https://example.com/about") > score_url("https://example.com/blog")

def test_excludes_static_assets():
    assert score_url("https://example.com/logo.png") == -100

def test_rank_prioritizes_homepage():
    urls = [
        "https://example.com/blog",
        "https://example.com/about",
        "https://example.com",
    ]
    ranked = rank_urls(urls, max_pages=3)
    assert ranked[0] == "https://example.com"
