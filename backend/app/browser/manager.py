from playwright.async_api import async_playwright, BrowserContext, Page, Playwright
from typing import Optional
from loguru import logger
import os
import random
import asyncio
from datetime import datetime
from app.core.config import settings

class BrowserManager:
    def __init__(self):
        self.playwright: Optional[Playwright] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        
    async def start(self):
        logger.info("Launching Browser with persistent context...")
        self.playwright = await async_playwright().start()
        
        session_dir = os.path.abspath(settings.session_folder)
        os.makedirs(session_dir, exist_ok=True)
        
        self.context = await self.playwright.chromium.launch_persistent_context(
            user_data_dir=session_dir,
            headless=settings.headless,
            viewport={"width": 1280, "height": 720},
            args=["--disable-blink-features=AutomationControlled"]
        )
        
        pages = self.context.pages
        self.page = pages[0] if pages else await self.context.new_page()
        
    async def take_screenshot(self, milestone: str, order_id: str = "general"):
        if not self.page:
            return
        os.makedirs(settings.screenshot_folder, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{milestone}_{order_id}.png"
        path = os.path.join(settings.screenshot_folder, filename)
        await self.page.screenshot(path=path)
        logger.info(f"Screenshot saved: {path}")

    async def human_delay(self):
        delay = random.uniform(settings.human_delay_min_ms / 1000, settings.human_delay_max_ms / 1000)
        await asyncio.sleep(delay)
        
    async def stop(self):
        if self.context:
            await self.context.close()
        if self.playwright:
            await self.playwright.stop()
