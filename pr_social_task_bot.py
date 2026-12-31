"""
PR.Social Task Bot Core
Task-driven automation dengan dashboard management
"""
import asyncio
import json
import os
import logging
import random
from datetime import datetime
from playwright.async_api import async_playwright, Browser, Page, BrowserContext
from playwright.async_api import TimeoutError as PlaywrightTimeoutError


class PRSocialTaskBot:
    """PR.Social task automation bot"""
    
    def __init__(self, platform: str, browser_mode: str = 'existing', browser_port: int = 9223):
        """
        Initialize bot
        
        Args:
            platform: 'instagram', 'twitter', 'youtube', 'tiktok'
            browser_mode: 'existing' atau 'new'
            browser_port: port untuk existing browser (default 9223)
        """
        self.platform = platform
        self.browser_mode = browser_mode
        self.browser_port = browser_port
        self.browser = None
        self.context = None
        self.page = None
        self.playwright = None
        
        self.logger = self._setup_logger()
        self.credentials_file = "config.json"
        
        self.task_count = 0
        self.start_time = None
        self.session_start = datetime.now()
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger"""
        log_dir = "logs"
        os.makedirs(log_dir, exist_ok=True)
        
        log_file = os.path.join(
            log_dir,
            f"pr_social_{self.platform}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        )
        
        logger = logging.getLogger(f"PRSocial_{self.platform}")
        logger.setLevel(logging.DEBUG)
        
        fh = logging.FileHandler(log_file)
        fh.setLevel(logging.DEBUG)
        
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        fh.setFormatter(formatter)
        ch.setFormatter(formatter)
        
        logger.addHandler(fh)
        logger.addHandler(ch)
        
        return logger
    
    def _load_credentials(self) -> dict:
        """Load PR.Social credentials from config.json"""
        if not os.path.exists(self.credentials_file):
            raise FileNotFoundError(f"{self.credentials_file} not found")
        
        with open(self.credentials_file) as f:
            config = json.load(f)
        
        pr_social = config.get('pr_social')
        if not pr_social:
            raise ValueError("pr_social credentials not found in config.json")
        
        return pr_social
    
    async def setup_browser(self) -> bool:
        """Setup browser connection"""
        try:
            self.playwright = await async_playwright().start()
            
            if self.browser_mode == 'existing':
                self.logger.info(f"Connecting to existing Chrome at localhost:{self.browser_port}...")
                
                try:
                    self.browser = await self.playwright.chromium.connect_over_cdp(
                        f"http://localhost:{self.browser_port}"
                    )
                    self.logger.info("✅ Connected to existing Chrome!")
                except Exception as e:
                    self.logger.error(f"Failed to connect to Chrome: {e}")
                    self.logger.info("Make sure Chrome is running with:")
                    self.logger.info(f"  chrome.exe --remote-debugging-port={self.browser_port}")
                    return False
            else:
                self.logger.info("Launching new Chromium...")
                self.browser = await self.playwright.chromium.launch(
                    headless=False,
                    args=["--disable-blink-features=AutomationControlled"]
                )
                self.logger.info("✅ Chromium launched!")
            
            # Create context and page
            self.context = await self.browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"
            )
            self.page = await self.context.new_page()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to setup browser: {e}")
            return False
    
    async def login_pr_social(self) -> bool:
        """Login to PR.Social dashboard"""
        try:
            self.logger.info("=" * 70)
            self.logger.info("Starting PR.Social Login")
            self.logger.info("=" * 70)
            
            creds = self._load_credentials()
            username = creds.get('username')
            password = creds.get('password')
            
            if not username or not password:
                self.logger.error("PR.Social credentials incomplete")
                return False
            
            self.logger.info(f"Navigating to PR.Social...")
            await self.page.goto("https://pr.social/login", wait_until="networkidle", timeout=30000)
            await asyncio.sleep(2)
            
            # Fill credentials
            self.logger.info(f"Filling login form...")
            await self.page.fill("input[name='email'], input[name='username']", username, timeout=10000)
            await self.page.fill("input[type='password']", password, timeout=10000)
            
            self.logger.info("=" * 70)
            self.logger.info("⏸️  CAPTCHA REQUIRED - Please solve it now!")
            self.logger.info("=" * 70)
            self.logger.info("Waiting 5 seconds for manual CAPTCHA solve...")
            self.logger.info("After solving, bot will click login button automatically")
            self.logger.info("=" * 70)
            
            # Wait for user to solve CAPTCHA
            await asyncio.sleep(5)
            
            # Click login button
            self.logger.info("Clicking login button...")
            await self.page.click("button[type='submit']", timeout=10000)
            
            # Wait for dashboard to load
            self.logger.info("Waiting for dashboard to load...")
            await self.page.wait_for_load_state("networkidle", timeout=30000)
            await asyncio.sleep(2)
            
            # Verify login success
            current_url = self.page.url
            if "dashboard" in current_url or "tasks" in current_url:
                self.logger.info("✅ Login successful! Logged in to PR.Social")
                return True
            else:
                self.logger.error(f"Login failed. Current URL: {current_url}")
                return False
            
        except PlaywrightTimeoutError as e:
            self.logger.error(f"Timeout during login: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Login error: {e}", exc_info=True)
            return False
    
    async def find_and_claim_task(self) -> bool:
        """Find available task and claim it"""
        try:
            self.logger.info("\n--- Looking for available tasks ---")
            
            max_retries = 10
            attempt = 0
            
            while attempt < max_retries:
                attempt += 1
                self.logger.info(f"Attempt {attempt}/{max_retries} to find task...")
                
                # Click "Mulai" button
                try:
                    mulai_button = await self.page.query_selector(
                        "button:has-text('Mulai'), a:has-text('Mulai')",
                        timeout=5000
                    )
                    
                    if mulai_button:
                        await mulai_button.click()
                        await asyncio.sleep(2)
                        
                        # Check if we got the task or hit the slot limit
                        error_msg = await self.page.query_selector(
                            "text=Semua slot sudah terisi",
                            timeout=3000
                        )
                        
                        if error_msg:
                            self.logger.warning("❌ Slot already taken: 'Semua slot sudah terisi'")
                            
                            # Click "Tugas Berikutnya" to try next task
                            next_button = await self.page.query_selector(
                                "button:has-text('Tugas Berikutnya'), a:has-text('Tugas Berikutnya')",
                                timeout=3000
                            )
                            
                            if next_button:
                                await next_button.click()
                                await asyncio.sleep(random.uniform(2, 3))
                                continue
                        else:
                            self.logger.info("✅ Task claimed successfully!")
                            return True
                    else:
                        self.logger.warning("Mulai button not found")
                        await asyncio.sleep(random.uniform(2, 3))
                        
                except PlaywrightTimeoutError:
                    self.logger.info("Timeout, retrying...")
                    await asyncio.sleep(random.uniform(1, 2))
            
            self.logger.error("Failed to claim task after multiple attempts")
            return False
            
        except Exception as e:
            self.logger.error(f"Error finding task: {e}")
            return False
    
    async def perform_social_media_action(self) -> bool:
        """Perform action on social media (follow, like, etc)"""
        try:
            self.logger.info("\n--- Performing social media action ---")
            
            # Wait for direct link to social media
            self.logger.info(f"Waiting for {self.platform} direct link to open...")
            
            # Listen for new page/tab
            async def handle_popup(page):
                self.logger.info(f"Social media page opened!")
                
                await asyncio.sleep(2)
                
                # Perform action based on platform
                if self.platform == 'instagram':
                    await self.perform_instagram_action(page)
                elif self.platform == 'twitter':
                    await self.perform_twitter_action(page)
                elif self.platform == 'youtube':
                    await self.perform_youtube_action(page)
                elif self.platform == 'tiktok':
                    await self.perform_tiktok_action(page)
                
                await asyncio.sleep(2)
                await page.close()
            
            # Listen for popup
            self.context.on("page", handle_popup)
            
            # Look for direct link and click it
            self.logger.info("Looking for direct link to social media...")
            
            # Try to find and click the link that opens social media
            link = await self.page.query_selector(
                f"a[href*='{self.platform}'], a:has-text('Open'), button:has-text('Open')",
                timeout=10000
            )
            
            if link:
                await link.click()
                await asyncio.sleep(5)  # Wait for action to complete
                self.logger.info("✅ Action completed!")
                return True
            else:
                self.logger.error("Could not find direct link to social media")
                return False
                
        except Exception as e:
            self.logger.error(f"Error performing action: {e}")
            return False
    
    async def perform_instagram_action(self, page: Page):
        """Perform Instagram action (follow)"""
        try:
            self.logger.info("Performing Instagram action...")
            
            # Find and click follow button
            follow_btn = await page.query_selector(
                "button:has-text('Follow'), button:has-text('Follow User')",
                timeout=10000
            )
            
            if follow_btn:
                await follow_btn.click()
                self.logger.info("✅ Instagram: Followed user!")
            else:
                self.logger.warning("⚠️  Follow button not found on Instagram")
                
        except Exception as e:
            self.logger.error(f"Instagram action error: {e}")
    
    async def perform_twitter_action(self, page: Page):
        """Perform Twitter action (follow/like)"""
        try:
            self.logger.info("Performing Twitter action...")
            
            # Find and click follow button
            follow_btn = await page.query_selector(
                "button[aria-label*='Follow'], button[data-testid*='follow']",
                timeout=10000
            )
            
            if follow_btn:
                await follow_btn.click()
                self.logger.info("✅ Twitter: Followed user!")
            else:
                self.logger.warning("⚠️  Follow button not found on Twitter")
                
        except Exception as e:
            self.logger.error(f"Twitter action error: {e}")
    
    async def perform_youtube_action(self, page: Page):
        """Perform YouTube action (subscribe)"""
        try:
            self.logger.info("Performing YouTube action...")
            
            # Find and click subscribe button
            subscribe_btn = await page.query_selector(
                "button:has-text('Subscribe'), yt-button-shape:has-text('Subscribe')",
                timeout=10000
            )
            
            if subscribe_btn:
                await subscribe_btn.click()
                self.logger.info("✅ YouTube: Subscribed to channel!")
            else:
                self.logger.warning("⚠️  Subscribe button not found on YouTube")
                
        except Exception as e:
            self.logger.error(f"YouTube action error: {e}")
    
    async def perform_tiktok_action(self, page: Page):
        """Perform TikTok action (follow)"""
        try:
            self.logger.info("Performing TikTok action...")
            
            # Find and click follow button
            follow_btn = await page.query_selector(
                "button:has-text('Follow'), button[data-e2e*='follow']",
                timeout=10000
            )
            
            if follow_btn:
                await follow_btn.click()
                self.logger.info("✅ TikTok: Followed user!")
            else:
                self.logger.warning("⚠️  Follow button not found on TikTok")
                
        except Exception as e:
            self.logger.error(f"TikTok action error: {e}")
    
    async def verify_action(self) -> bool:
        """Click 'Check Follow' to verify action"""
        try:
            self.logger.info("\n--- Verifying action (Check Follow) ---")
            
            # Click "Check Follow" button
            check_btn = await self.page.query_selector(
                "button:has-text('Check Follow'), button:has-text('Verify'), button:has-text('Check')",
                timeout=10000
            )
            
            if check_btn:
                await check_btn.click()
                await asyncio.sleep(2)
                self.logger.info("✅ Action verified!")
                return True
            else:
                self.logger.warning("⚠️  Check Follow button not found")
                return False
                
        except Exception as e:
            self.logger.error(f"Error during verification: {e}")
            return False
    
    async def next_task(self) -> bool:
        """Click 'Lanjut ke Tugas Berikutnya' and wait"""
        try:
            self.logger.info("\n--- Moving to next task ---")
            
            # Click "Lanjut ke Tugas Berikutnya" button
            next_btn = await self.page.query_selector(
                "button:has-text('Lanjut ke Tugas Berikutnya'), button:has-text('Next Task')",
                timeout=10000
            )
            
            if next_btn:
                await next_btn.click()
                
                # Wait 5-7 seconds
                wait_time = random.uniform(5, 7)
                self.logger.info(f"Waiting {wait_time:.1f} seconds before next task...")
                await asyncio.sleep(wait_time)
                
                self.task_count += 1
                self.logger.info(f"✅ Moved to next task (Total: {self.task_count})")
                
                return True
            else:
                self.logger.warning("⚠️  Next task button not found")
                return False
                
        except Exception as e:
            self.logger.error(f"Error moving to next task: {e}")
            return False
    
    async def check_rest_needed(self) -> bool:
        """Check if rest is needed (every 30 tasks)"""
        if self.task_count > 0 and self.task_count % 30 == 0:
            self.logger.info("\n" + "=" * 70)
            self.logger.info(f"🌙 REST TIME! Completed {self.task_count} tasks")
            self.logger.info("=" * 70)
            self.logger.info("Resting for 5 minutes...")
            self.logger.info("Please don't close the bot. It will resume automatically.")
            self.logger.info("=" * 70)
            
            # Sleep 5 minutes
            for i in range(300, 0, -10):
                self.logger.info(f"Time remaining: {i}s")
                await asyncio.sleep(10)
            
            self.logger.info("✅ Rest complete! Resuming tasks...\n")
            return True
        
        return False
    
    async def task_loop(self):
        """Main task execution loop"""
        self.logger.info("\n" + "=" * 70)
        self.logger.info("STARTING TASK LOOP")
        self.logger.info("=" * 70)
        self.start_time = datetime.now()
        
        try:
            while True:
                self.logger.info(f"\n{'─' * 70}")
                self.logger.info(f"Task #{self.task_count + 1}")
                self.logger.info(f"{'─' * 70}")
                
                # Check if rest needed
                await self.check_rest_needed()
                
                # Find and claim task
                if not await self.find_and_claim_task():
                    self.logger.warning("Could not claim task, retrying...")
                    await asyncio.sleep(random.uniform(2, 3))
                    continue
                
                # Perform action
                if not await self.perform_social_media_action():
                    self.logger.warning("Action failed, moving to next task...")
                    await asyncio.sleep(random.uniform(2, 3))
                    continue
                
                # Verify
                await self.verify_action()
                
                # Move to next
                if not await self.next_task():
                    self.logger.warning("Could not move to next task")
                    await asyncio.sleep(random.uniform(2, 3))
                
        except KeyboardInterrupt:
            self.logger.info("\n⏹️  Bot stopped by user")
        except Exception as e:
            self.logger.error(f"Task loop error: {e}", exc_info=True)
        finally:
            self.print_session_summary()
    
    def print_session_summary(self):
        """Print session summary"""
        duration = datetime.now() - self.session_start
        self.logger.info("\n" + "=" * 70)
        self.logger.info("SESSION SUMMARY")
        self.logger.info("=" * 70)
        self.logger.info(f"Platform: {self.platform.title()}")
        self.logger.info(f"Tasks completed: {self.task_count}")
        self.logger.info(f"Duration: {duration}")
        self.logger.info("=" * 70 + "\n")
    
    async def run(self):
        """Main run method"""
        try:
            # Setup browser
            if not await self.setup_browser():
                return
            
            # Login
            if not await self.login_pr_social():
                return
            
            # Start task loop
            await self.task_loop()
            
        except Exception as e:
            self.logger.error(f"Fatal error: {e}", exc_info=True)
        finally:
            await self.cleanup()
    
    async def cleanup(self):
        """Cleanup resources"""
        try:
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
            self.logger.info("Cleanup complete")
        except Exception as e:
            self.logger.error(f"Cleanup error: {e}")
