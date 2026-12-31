"""
TikTok Automation Module
Standalone TikTok automation dengan Playwright (browser visible)
Sequential execution - 1 browser instance
"""
import asyncio
import json
import os
import logging
from datetime import datetime
from playwright.async_api import async_playwright

class TikTokAutomation:
    """TikTok automation dengan browser visible"""
    
    def __init__(self):
        self.name = "TikTok"
        self.browser = None
        self.page = None
        self.playwright = None
        self.logger = self._setup_logger()
        self.credentials_file = "credentials.json"
        self.headless = False  # Always visible
        
    def _setup_logger(self):
        """Setup separate logger untuk TikTok"""
        log_dir = "logs"
        os.makedirs(log_dir, exist_ok=True)
        
        log_file = os.path.join(log_dir, f"tiktok_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
        
        logger = logging.getLogger("TikTok")
        logger.setLevel(logging.DEBUG)
        
        # File handler
        fh = logging.FileHandler(log_file)
        fh.setLevel(logging.DEBUG)
        
        # Console handler
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        
        # Formatter
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        fh.setFormatter(formatter)
        ch.setFormatter(formatter)
        
        logger.addHandler(fh)
        logger.addHandler(ch)
        
        return logger
    
    def _load_credentials(self) -> dict:
        """Load TikTok credentials"""
        if not os.path.exists(self.credentials_file):
            self.logger.error(f"{self.credentials_file} not found")
            raise FileNotFoundError(f"{self.credentials_file} not found")
        
        with open(self.credentials_file) as f:
            creds = json.load(f)
        
        tiktok_creds = creds.get("tiktok")
        if not tiktok_creds:
            raise ValueError("TikTok credentials not found in credentials.json")
        
        return tiktok_creds
    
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
        """Navigate to TikTok login (manual login required)"""
        try:
            self.logger.info("Navigating to TikTok login page...")
            await self.page.goto("https://www.tiktok.com/login", wait_until="networkidle", timeout=15000)
            
            self.logger.info("Please login manually in the browser window")
            self.logger.info("Waiting 60 seconds for manual login...")
            
            # Wait for 60 seconds for user to login
            await asyncio.sleep(60)
            
            # Check if still on login page
            current_url = self.page.url
            if "login" in current_url:
                self.logger.warning("Still on login page - login may have failed")
                return False
            
            self.logger.info("Login successful!")
            await asyncio.sleep(2)
            return True
            
        except asyncio.TimeoutError:
            self.logger.error("Browser timeout during login")
            return False
        except Exception as e:
            self.logger.error(f"Login error: {e}")
            return False
    
    async def perform_actions(self):
        """Perform TikTok automation actions"""
        try:
            self.logger.info("Performing TikTok automation actions...")
            
            # Navigate to home
            await self.page.goto("https://www.tiktok.com/foryou", wait_until="networkidle", timeout=15000)
            await asyncio.sleep(2)
            
            self.logger.info("Successfully navigated to TikTok home")
            
            # In simulation mode, just show it's ready
            self.logger.info("TikTok automation ready for tasks:")
            self.logger.info("  - Like videos")
            self.logger.info("  - Follow users")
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
            
            # Load credentials
            creds = self._load_credentials()
            self.logger.info(f"Credentials loaded for: {creds.get('username', 'unknown')}")
            
            # Launch browser
            if not await self.launch_browser():
                return False
            
            # Manual login
            if not await self.login():
                await self.close()
                return False
            
            # Perform actions
            if not await self.perform_actions():
                await self.close()
                return False
            
            self.logger.info(f"{self.name} automation completed successfully!")
            self.logger.info("=" * 70)
            
            # Keep browser open for 5 seconds so user can see
            await asyncio.sleep(5)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}", exc_info=True)
            return False
            
        finally:
            await self.close()
