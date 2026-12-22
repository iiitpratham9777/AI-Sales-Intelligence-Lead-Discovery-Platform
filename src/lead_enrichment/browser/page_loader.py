from __future__ import annotations
import time
from dataclasses import dataclass
from typing import Optional
from playwright.async_api import Page
from lead_enrichment.observability.logging import get_logger

logger = get_logger(__name__)

@dataclass
class PageFetchResult:
    url: str
    status_code: Optional[int] = None
    success: bool = False
    html: Optional[str] = None
    error: Optional[str] = None
    load_time_ms: int = 0
    final_url: Optional[str] = None

async def load_page(page: Page, url: str, timeout_ms: int = 30000) -> PageFetchResult:
    start = time.monotonic()
    try:
        response = await page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
        elapsed = int((time.monotonic() - start) * 1000)
        if response is None:
            return PageFetchResult(url=url, success=False, error="No response received",
                                   load_time_ms=elapsed, final_url=page.url)
        status = response.status
        if status >= 400:
            return PageFetchResult(url=url, status_code=status, success=False,
                                   error=f"HTTP {status}", load_time_ms=elapsed,
                                   final_url=page.url)
        try:
            await page.wait_for_load_state("networkidle", timeout=5000)
        except Exception:
            pass
        html = await page.content()
        return PageFetchResult(
            url=url, status_code=status, success=True, html=html,
            load_time_ms=elapsed, final_url=page.url,
        )
    except Exception as exc:
        elapsed = int((time.monotonic() - start) * 1000)
        msg = str(exc)[:500]
        logger.warning("page_load_failed", url=url, error=msg)
        return PageFetchResult(url=url, success=False, error=msg, load_time_ms=elapsed,
                               final_url=page.url)
