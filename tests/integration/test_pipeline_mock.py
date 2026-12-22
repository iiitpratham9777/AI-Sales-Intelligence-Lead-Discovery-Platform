import pytest
from lead_enrichment.config import AppConfig
from lead_enrichment.browser.browser_manager import BrowserManager
from lead_enrichment.pipeline.enrichment import enrich_domain

@pytest.mark.asyncio
async def test_enrich_with_mock():
    config = AppConfig(mock_mode=True)
    config.browser.max_pages_per_domain = 2
    browser = BrowserManager(config.browser)
    try:
        result = await enrich_domain("example.com", config, browser)
        assert result.domain == "example.com"
        assert result.status in ("success", "partial", "failed")
        assert 0.0 <= result.confidence_score <= 1.0
    finally:
        await browser.stop()
