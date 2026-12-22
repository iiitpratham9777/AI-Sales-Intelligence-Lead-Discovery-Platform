from __future__ import annotations
import asyncio
from contextlib import asynccontextmanager
from typing import AsyncIterator
from playwright.async_api import Browser, BrowserContext, Page, async_playwright
from lead_enrichment.config import BrowserConfig
from lead_enrichment.observability.logging import get_logger

logger = get_logger(__name__)

class BrowserManager:
    def __init__(self, config: BrowserConfig):
        self.config = config
        self._playwright = None
        self._browser: Browser | None = None
        self._start_lock = asyncio.Lock()

    async def start(self) -> None:
        if self._browser:
            return
        async with self._start_lock:
            if self._browser:
                return
            self._playwright = await async_playwright().start()
            self._browser = await self._playwright.chromium.launch(
                headless=self.config.headless,
                args=["--disable-blink-features=AutomationControlled"],
            )
            logger.info("browser_started", headless=self.config.headless)

    async def stop(self) -> None:
        if self._browser:
            await self._browser.close()
            self._browser = None
        if self._playwright:
            await self._playwright.stop()
            self._playwright = None
        logger.info("browser_stopped")

    @asynccontextmanager
    async def new_page(self) -> AsyncIterator[Page]:
        await self.start()
        assert self._browser is not None
        context: BrowserContext = await self._browser.new_context(
            viewport={
                "width": self.config.viewport_width,
                "height": self.config.viewport_height,
            },
            user_agent=self.config.user_agent,
            ignore_https_errors=True,
        )
        page = await context.new_page()
        page.set_default_timeout(self.config.timeout_ms)
        page.set_default_navigation_timeout(self.config.timeout_ms)
        try:
            yield page
        finally:
            await page.close()
            await context.close()
