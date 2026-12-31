"""
YouTube Automation Module
Standalone YouTube automation dengan Playwright (browser visible)
"""
import asyncio
import json
import os
import logging
from datetime import datetime
from playwright.async_api import async_playwright

class YouTubeAutomation:
    """YouTube automation dengan browser visible"""
    
    def __init__(self):
        self.name = "YouTube"
        self.browser = None
        self.page = None
        self.playwright = None
        self.logger = self._setup_logger()
        self.credentials_file = "credentials.json"
        self.headless = False
        
    def _setup_logger(self):
        """Setup separate logger untuk YouTube"""
        log_dir = "logs"
        os.makedirs(log_dir, exist_ok=True)
        
        log_file = os.path.join(log_dir, f"youtube_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
        
        logger = logging.getLogger("YouTube")
        logger.setLevel(logging.DEBUG)
        
        fh = logging.FileHandler(log_file)
        fh.setLevel(logging.DEBUG)
        
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        fh.setFormatter(formatter)
        ch.setFormatter(formatter)
        
        logger.addHandler(fh)
        logger.addHandler(ch)
        
        return logger
    
    def _load_credentials(self) -> dict:
        """Load YouTube credentials"""
        if not os.path.exists(self.credentials_file):
            self.logger.error(f"{self.credentials_file} not found")
            raise FileNotFoundError(f"{self.credentials_file} not found")
        
        with open(self.credentials_file) as f:
            creds = json.load(f)
        
        youtube_creds = creds.get("youtube")
        if not youtube_creds:
            raise ValueError("YouTube credentials not found in credentials.json")
        
        return youtube_creds
    
    async def launch_browser(self):
        """Launch Chromium browser"""
        try:
            self.logger.info(f"Launching Chromium (headless={self.headless})...")
            
            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(
                headless=self.headless,
                args=["--disable-blink-features=AutomationControlled"]
            )
            
            self.context = await self.browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"
            )
            self.page = await self.context.new_page()
            
            self.logger.info("Browser launched successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to launch browser: {e}")
            return False
    
    async def login(self) -> bool:
        """Navigate to YouTube (manual login if needed)"""
        try:
            self.logger.info("Navigating to YouTube...")
            await self.page.goto("https://www.youtube.com", wait_until="networkidle", timeout=15000)
            
            self.logger.info("Please login via Google if needed (30 seconds)")
            self.logger.info("Or skip if already logged in...")
            
            await asyncio.sleep(30)
            
            self.logger.info("Ready!")
            return True
            
        except asyncio.TimeoutError:
            self.logger.error("Browser timeout")
            return False
        except Exception as e:
            self.logger.error(f"Error: {e}")
            return False
    
    async def perform_actions(self):
        """Perform YouTube automation actions"""
        try:
            self.logger.info("Performing YouTube automation actions...")
            
            await self.page.goto("https://www.youtube.com/feed/trending", wait_until="networkidle", timeout=15000)
            await asyncio.sleep(2)
            
            self.logger.info("Successfully navigated to YouTube trending")
            self.logger.info("YouTube automation ready for tasks:")
            self.logger.info("  - Like videos")
            self.logger.info("  - Subscribe to channels")
            self.logger.info("  - Comment on videos")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error during automation: {e}")
            return False
    
    async def close(self):
        """Close browser"""
        try:
            if self.browser:
                await self.context.close()
                await self.browser.close()
                await self.playwright.stop()
                self.logger.info("Browser closed")
        except Exception as e:
            self.logger.error(f"Error closing browser: {e}")
    
    async def run(self) -> bool:
        """Main run method"""
        try:
            self.logger.info("=" * 70)
            self.logger.info(f"Starting {self.name} Automation")
            self.logger.info("=" * 70)
            
            creds = self._load_credentials()
            self.logger.info(f"Credentials loaded for: {creds.get('email', 'unknown')}")
            
            if not await self.launch_browser():
                return False
            
            if not await self.login():
                await self.close()
                return False
            
            if not await self.perform_actions():
                await self.close()
                return False
            
            self.logger.info(f"{self.name} automation completed successfully!")
            self.logger.info("=" * 70)
            
            await asyncio.sleep(5)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}", exc_info=True)
            return False
            
        finally:
            await self.close()
