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
        
        # Task state
        self.current_task_type = None  # 'follow', 'like', 'comment'
        self.comment_text = None
        self.screenshot_path = None
        
        # Create screenshots directory
        os.makedirs("screenshots", exist_ok=True)
        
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
        
        fh = logging.FileHandler(log_file, encoding='utf-8')
        fh.setLevel(logging.DEBUG)
        
        # Console handler with UTF-8 for Windows
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        
        # Fix Windows encoding (replace unsupported chars with ASCII equivalents)
        try:
            if hasattr(ch.stream, 'reconfigure'):
                ch.stream.reconfigure(encoding='utf-8')
        except:
            pass  # Fallback if reconfigure not available
        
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
                    self.logger.info("[OK] Connected to existing Chrome!")
                    
                    # Get existing pages
                    pages = self.browser.contexts[0].pages if self.browser.contexts else []
                    
                    if pages:
                        # Reuse existing page (first one)
                        self.page = pages[0]
                        self.context = self.browser.contexts[0]
                        self.logger.info(f"[OK] Reusing existing page (total pages: {len(pages)})")
                    else:
                        # Create new page if no pages exist
                        self.context = await self.browser.new_context(
                            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"
                        )
                        self.page = await self.context.new_page()
                        self.logger.info("[OK] Created new page")
                    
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
                
                self.context = await self.browser.new_context(
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"
                )
                self.page = await self.context.new_page()
                self.logger.info("[OK] Chromium launched!")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to setup browser: {e}")
            return False
    
    async def check_already_logged_in(self) -> bool:
        """Check if already logged in to PR.Social dashboard"""
        try:
            self.logger.info("\nChecking if already logged in to PR.Social...")
            
            # Get current URL
            current_url = self.page.url
            self.logger.info(f"Current URL: {current_url}")
            
            # Check if on dashboard
            if "dashboard" in current_url or "tasks" in current_url or "account" in current_url:
                self.logger.info("[OK] Already on PR.Social dashboard!")
                return True
            
            # Navigate to PR.Social dashboard
            self.logger.info("Navigating to PR.Social dashboard...")
            await self.page.goto("https://pr.social/dashboard", wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(2)
            
            # Check if still on login page
            current_url = self.page.url
            if "login" in current_url:
                self.logger.info("[NOTE] On login page - need to login")
                return False
            else:
                self.logger.info("[OK] Successfully accessed dashboard (already logged in!)")
                return True
                
        except Exception as e:
            self.logger.error(f"Error checking login status: {e}")
            return False
    
    async def login_pr_social(self) -> bool:
        """Login to PR.Social - Trigger CAPTCHA first by clicking login immediately"""
        try:
            self.logger.info("=" * 70)
            self.logger.info("Starting PR.Social Login (Trigger CAPTCHA First)")
            self.logger.info("=" * 70)
            
            creds = self._load_credentials()
            username = creds.get('username')
            password = creds.get('password')
            
            if not username or not password:
                self.logger.error("PR.Social credentials incomplete")
                return False
            
            self.logger.info("Navigating to PR.Social login...")
            await self.page.goto("https://pr.social/login", wait_until="domcontentloaded", timeout=60000)
            await asyncio.sleep(2)
            
            # STEP 1: IMMEDIATELY click "Masuk" button to trigger CAPTCHA popup
            self.logger.info("=" * 70)
            self.logger.info("[WAIT] Clicking login button immediately to trigger CAPTCHA...")
            self.logger.info("=" * 70)
            
            login_button_selectors = [
                "button:has-text('Masuk')",
                "button:has-text('Sign in')",
                "button:has-text('Log in')",
                "button[type='submit']",
                "input[type='submit']",
                "button.btn"
            ]
            
            login_clicked = False
            for selector in login_button_selectors:
                try:
                    login_btn = await self.page.wait_for_selector(selector, timeout=3000)
                    if login_btn:
                        await login_btn.click()
                        self.logger.info(f"Initial login button clicked (selector: {selector})")
                        login_clicked = True
                        break
                except:
                    continue
            
            if not login_clicked:
                self.logger.warning("Initial login button not found, continuing to fill form anyway...")
            
            # STEP 2: Wait for user to solve CAPTCHA popup (10 seconds)
            self.logger.info("=" * 70)
            self.logger.info("[WAIT] SOLVE CAPTCHA NOW - Waiting 10 seconds...")
            self.logger.info("=" * 70)
            await asyncio.sleep(10)
            
            # STEP 3: Fill credentials
            self.logger.info(f"Filling login form...")
            
            try:
                # Find email/username field
                email_selectors = [
                    "input[type='text']",
                    "input[type='email']", 
                    "input[name='log']",
                    "input[placeholder*='Email']",
                    "input[placeholder*='name']"
                ]
                
                email_field = None
                for selector in email_selectors:
                    try:
                        email_field = await self.page.wait_for_selector(selector, timeout=3000)
                        if email_field:
                            break
                    except:
                        continue
                
                if email_field:
                    await email_field.fill(username)
                    self.logger.info(f"Email/username filled: {username}")
                else:
                    self.logger.error("Email field not found!")
                    return False
                
                # Find password field
                password_field = await self.page.wait_for_selector("input[type='password']", timeout=5000)
                
                if password_field:
                    await password_field.fill(password)
                    self.logger.info("Password filled")
                else:
                    self.logger.error("Password field not found!")
                    return False
                    
            except Exception as e:
                self.logger.error(f"Error filling form: {e}")
                return False
            
            # STEP 4: Click login button again to submit
            self.logger.info("Clicking submit login button...")
            
            login_clicked = False
            for selector in login_button_selectors:
                try:
                    login_btn = await self.page.wait_for_selector(selector, timeout=3000)
                    if login_btn:
                        await login_btn.click()
                        self.logger.info(f"Submit button clicked (selector: {selector})")
                        login_clicked = True
                        break
                except:
                    continue
            
            if not login_clicked:
                self.logger.error("Submit button not found!")
                return False
            
            # STEP 5: Wait for dashboard to load
            self.logger.info("Waiting for dashboard to load...")
            await self.page.wait_for_load_state("domcontentloaded", timeout=60000)
            await asyncio.sleep(3)
            
            # Verify login success
            current_url = self.page.url
            if "dashboard" in current_url or "tasks" in current_url:
                self.logger.info("[OK] Login successful! Logged in to PR.Social")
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
    
    async def detect_task_type(self) -> str:
        """Detect task type: follow, like, or comment"""
        try:
            # Check for comment task (3 columns: Salin Komentar, Buka Postingan, Screenshot)
            salin_button = await self.page.query_selector(
                "button:has-text('Salin Komentar'), button:has-text('Copy Comment')",
                timeout=2000
            )
            
            if salin_button:
                self.logger.info("[NOTE] Detected: COMMENT task (3 columns)")
                return "comment"
            
            # Check if it's follow or like (2 columns: Buka Profil/Postingan, Konfirmasi)
            # Differentiate by checking URL or button text
            buka_button = await self.page.query_selector(
                "button:has-text('Buka Profil'), button:has-text('Buka Postingan'), a:has-text('Buka')",
                timeout=2000
            )
            
            if buka_button:
                button_text = await buka_button.inner_text()
                
                if "Postingan" in button_text or "Post" in button_text:
                    self.logger.info("[LIKE]  Detected: LIKE task (2 columns)")
                    return "like"
                else:
                    self.logger.info("[USER] Detected: FOLLOW task (2 columns)")
                    return "follow"
            
            # Default to follow if cannot detect
            self.logger.warning("[WARN]  Could not detect task type, defaulting to FOLLOW")
            return "follow"
            
        except Exception as e:
            self.logger.error(f"Error detecting task type: {e}")
            return "follow"
    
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
                            self.logger.warning("[FAIL] Slot already taken: 'Semua slot sudah terisi'")
                            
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
                            self.logger.info("[OK] Task claimed successfully!")
                            
                            # Detect task type
                            self.current_task_type = await self.detect_task_type()
                            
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
        """Perform action based on task type"""
        try:
            self.logger.info("\n--- Performing social media action ---")
            self.logger.info(f"Task type: {self.current_task_type.upper()}")
            
            if self.current_task_type == "follow":
                return await self.perform_follow_action()
            elif self.current_task_type == "like":
                return await self.perform_like_action()
            elif self.current_task_type == "comment":
                return await self.perform_comment_action()
            else:
                self.logger.error(f"Unknown task type: {self.current_task_type}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error performing action: {e}")
            return False
    
    async def perform_follow_action(self) -> bool:
        """Perform Follow action"""
        try:
            self.logger.info("[USER] Executing FOLLOW action...")
            
            # Wait for direct link to Instagram profile
            async def handle_popup(page):
                self.logger.info("Instagram profile opened!")
                await asyncio.sleep(2)
                
                # Find and click follow button
                follow_btn = await page.query_selector(
                    "button:has-text('Follow'), button[aria-label*='Follow']",
                    timeout=10000
                )
                
                if follow_btn:
                    await follow_btn.click()
                    self.logger.info("[OK] Follow button clicked!")
                else:
                    self.logger.warning("[WARN]  Follow button not found")
                
                await asyncio.sleep(2)
                await page.close()
            
            # Listen for popup
            self.context.on("page", handle_popup)
            
            # Look for direct link and click it
            self.logger.info("Looking for direct link to Instagram profile...")
            link = await self.page.query_selector(
                "a[href*='instagram'], button:has-text('Buka Profil')",
                timeout=10000
            )
            
            if link:
                await link.click()
                await asyncio.sleep(5)
                self.logger.info("[OK] Follow action completed!")
                return True
            else:
                self.logger.error("Could not find direct link to Instagram profile")
                return False
                
        except Exception as e:
            self.logger.error(f"Follow action error: {e}")
            return False
    
    async def perform_like_action(self) -> bool:
        """Perform Like action"""
        try:
            self.logger.info("[LIKE]  Executing LIKE action...")
            
            # Wait for direct link to Instagram post
            async def handle_popup(page):
                self.logger.info("Instagram post opened!")
                await asyncio.sleep(2)
                
                # Find and click like button
                like_btn = await page.query_selector(
                    "button[aria-label*='Like'], svg[aria-label*='Like']",
                    timeout=10000
                )
                
                if like_btn:
                    await like_btn.click()
                    self.logger.info("[OK] Like button clicked!")
                else:
                    self.logger.warning("[WARN]  Like button not found")
                
                await asyncio.sleep(2)
                await page.close()
            
            # Listen for popup
            self.context.on("page", handle_popup)
            
            # Look for direct link and click it
            self.logger.info("Looking for direct link to Instagram post...")
            link = await self.page.query_selector(
                "a[href*='instagram'], button:has-text('Buka Postingan')",
                timeout=10000
            )
            
            if link:
                await link.click()
                await asyncio.sleep(5)
                self.logger.info("[OK] Like action completed!")
                return True
            else:
                self.logger.error("Could not find direct link to Instagram post")
                return False
                
        except Exception as e:
            self.logger.error(f"Like action error: {e}")
            return False
    
    async def perform_comment_action(self) -> bool:
        """Perform Comment action with screenshot"""
        try:
            self.logger.info("[COMMENT] Executing COMMENT action (3 steps)...")
            
            # STEP 1: Copy comment text
            self.logger.info("\n[STEP 1/3] Copying comment text...")
            salin_btn = await self.page.query_selector(
                "button:has-text('Salin Komentar'), button:has-text('Copy Comment')",
                timeout=5000
            )
            
            if salin_btn:
                await salin_btn.click()
                self.logger.info("[OK] Comment copied to clipboard!")
                await asyncio.sleep(1)
            else:
                self.logger.warning("[WARN]  Copy comment button not found")
                return False
            
            # STEP 2: Open post and paste comment
            self.logger.info("\n[STEP 2/3] Opening post and pasting comment...")
            
            async def handle_comment_popup(page):
                self.logger.info("Instagram post opened!")
                await asyncio.sleep(2)
                
                # Find comment input field
                comment_field = await page.query_selector(
                    "textarea[aria-label*='comment'], input[placeholder*='comment'], textarea[placeholder*='Add a comment']",
                    timeout=10000
                )
                
                if comment_field:
                    self.logger.info("Found comment field, pasting comment...")
                    
                    # Focus on field
                    await comment_field.click()
                    await asyncio.sleep(0.5)
                    
                    # Paste comment (Ctrl+V)
                    await page.keyboard.press("Control+V")
                    self.logger.info("[OK] Comment pasted!")
                    await asyncio.sleep(1)
                    
                    # Find and click submit button
                    submit_btn = await page.query_selector(
                        "button:has-text('Post'), button:has-text('Share'), button[type='submit']",
                        timeout=5000
                    )
                    
                    if submit_btn:
                        await submit_btn.click()
                        self.logger.info("[OK] Comment submitted!")
                        await asyncio.sleep(3)  # Wait for comment to appear
                        
                        # STEP 3: Take screenshot
                        self.logger.info("\n[STEP 3/3] Taking screenshot...")
                        self.screenshot_path = f"screenshots/comment_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                        
                        await page.screenshot(path=self.screenshot_path)
                        self.logger.info(f"[OK] Screenshot saved: {self.screenshot_path}")
                    else:
                        self.logger.warning("[WARN]  Submit button not found")
                else:
                    self.logger.warning("[WARN]  Comment field not found")
                
                await asyncio.sleep(2)
                await page.close()
            
            # Listen for popup
            self.context.on("page", handle_comment_popup)
            
            # Click link to open post
            link = await self.page.query_selector(
                "a[href*='instagram'], button:has-text('Buka Postingan')",
                timeout=10000
            )
            
            if link:
                await link.click()
                await asyncio.sleep(8)  # Wait for action to complete
                self.logger.info("[OK] Comment action completed!")
                return True
            else:
                self.logger.error("Could not find direct link to Instagram post")
                return False
                
        except Exception as e:
            self.logger.error(f"Comment action error: {e}")
            return False
    
    async def verify_action(self) -> bool:
        """Click verify button based on task type"""
        try:
            self.logger.info("\n--- Verifying action ---")
            
            # For comment tasks, need to upload screenshot first
            if self.current_task_type == "comment":
                return await self.verify_comment_action()
            else:
                # For follow/like tasks
                return await self.verify_follow_or_like_action()
                
        except Exception as e:
            self.logger.error(f"Error during verification: {e}")
            return False
    
    async def verify_follow_or_like_action(self) -> bool:
        """Verify Follow or Like action"""
        try:
            task_name = "Check Follow" if self.current_task_type == "follow" else "Check Like"
            self.logger.info(f"Looking for '{task_name}' button...")
            
            check_btn = await self.page.query_selector(
                f"button:has-text('{task_name}'), button:has-text('Verify'), button:has-text('Check')",
                timeout=10000
            )
            
            if check_btn:
                await check_btn.click()
                await asyncio.sleep(2)
                self.logger.info(f"[OK] Action verified ({task_name})!")
                return True
            else:
                self.logger.warning(f"[WARN]  {task_name} button not found")
                return False
                
        except Exception as e:
            self.logger.error(f"Error verifying action: {e}")
            return False
    
    async def verify_comment_action(self) -> bool:
        """Verify Comment action by uploading screenshot"""
        try:
            self.logger.info("\n[STEP 3/3] Uploading screenshot...")
            
            if not self.screenshot_path or not os.path.exists(self.screenshot_path):
                self.logger.error("[WARN]  Screenshot not found!")
                return False
            
            # Look for file upload input
            file_input = await self.page.query_selector(
                "input[type='file'], input[accept*='image']",
                timeout=5000
            )
            
            if file_input:
                self.logger.info(f"Found file upload input, uploading {self.screenshot_path}...")
                await file_input.set_input_files(self.screenshot_path)
                await asyncio.sleep(2)
                self.logger.info("[OK] Screenshot uploaded!")
            else:
                self.logger.warning("[WARN]  File upload input not found, trying alternative upload method...")
            
            # Look for and click verify/check button
            check_btn = await self.page.query_selector(
                "button:has-text('Check Comment'), button:has-text('Verify'), button:has-text('Submit')",
                timeout=10000
            )
            
            if check_btn:
                await check_btn.click()
                await asyncio.sleep(2)
                self.logger.info("[OK] Comment verified!")
                return True
            else:
                self.logger.warning("[WARN]  Check Comment button not found")
                return False
                
        except Exception as e:
            self.logger.error(f"Error verifying comment: {e}")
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
                self.logger.info(f"[OK] Moved to next task (Total: {self.task_count})")
                
                return True
            else:
                self.logger.warning("[WARN]  Next task button not found")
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
            
            self.logger.info("[OK] Rest complete! Resuming tasks...\n")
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
            
            # Check if already logged in
            already_logged_in = await self.check_already_logged_in()
            
            if already_logged_in:
                self.logger.info("[OK] Using existing logged-in session!")
            else:
                # Need to login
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
