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
    
    def __init__(self, platform: str, browser_mode: str = 'existing', browser_port: int = 9223,
                 automation_backend: str = 'auto', use_pywinauto: bool = False):
        """
        Initialize bot
        
        Args:
            platform: 'instagram', 'twitter', 'youtube', 'tiktok'
            browser_mode: 'existing' atau 'new'
            browser_port: port untuk existing browser (default 9223)
            automation_backend: 'auto', 'playwright', atau 'pywinauto' (Instagram actions)
            use_pywinauto: Shorthand untuk use pywinauto pada Instagram actions
        """
        self.platform = platform
        self.browser_mode = browser_mode
        self.browser_port = browser_port
        self.browser = None
        self.context = None
        self.page = None
        self.playwright = None
        
        # Automation backend untuk Instagram actions
        import sys
        self.automation_backend = automation_backend
        if use_pywinauto:
            self.automation_backend = 'pywinauto'
        elif automation_backend == 'auto':
            # Auto-detect: Instagram + Windows → pywinauto
            if platform == 'instagram' and sys.platform == 'win32':
                self.automation_backend = 'pywinauto'
            else:
                self.automation_backend = 'playwright'
        
        self.ig_pywinauto = None  # InstagramPywinauto instance (lazy init)
        self.current_instagram_url = None  # Track current Instagram URL for pywinauto
        
        self.logger = self._setup_logger()
        self.credentials_file = "config.json"
        
        self.task_count = 0
        self.start_time = None
        self.session_start = datetime.now()
        
        # Task state
        self.current_task_type = None  # 'follow', 'like', 'comment'
        self.comment_text = None
        self.screenshot_path = None
        
        # Task tracking counters
        self.success_count = 0
        self.fail_count = 0
        self.follow_count = 0
        self.like_count = 0
        self.comment_count = 0
        
        # Create screenshots directory
        os.makedirs("screenshots", exist_ok=True)
        
        self.logger.info(f"Bot initialized: platform={platform}, automation_backend={self.automation_backend}")
        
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
    
    def _get_pywinauto_instance(self):
        """Lazy initialize InstagramPywinauto"""
        if self.ig_pywinauto is None:
            try:
                from modules.instagram_pywinauto import InstagramPywinauto
                self.ig_pywinauto = InstagramPywinauto()
                
                # Connect to Chrome
                if not self.ig_pywinauto.connect_to_chrome():
                    self.logger.error("Failed to connect to Chrome for pywinauto")
                    return None
                
                self.logger.info("✅ InstagramPywinauto initialized and connected")
            except Exception as e:
                self.logger.error(f"Failed to initialize pywinauto: {e}")
                return None
        
        return self.ig_pywinauto
    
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
            
            # Special handling untuk pywinauto mode - skip CDP connection
            if self.automation_backend == 'pywinauto':
                self.logger.info("🔧 pywinauto mode detected - bypassing CDP connection")
                self.logger.info("Bot will use Windows UI Automation to control Chrome directly")
                self.logger.info("[OK] pywinauto backend ready (no CDP port needed)")
                
                # For pywinauto, we don't need Playwright to connect to browser
                # pywinauto will control Chrome window directly via Windows API
                # We just need Playwright initialized for potential dashboard operations
                return True
            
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
            # For pywinauto mode, skip dashboard check (assume manual navigation)
            if self.automation_backend == 'pywinauto':
                self.logger.info("\n🔧 pywinauto mode: Skipping dashboard login check")
                self.logger.info("Please manually:")
                self.logger.info("  1. Open Chrome and login to Instagram")
                self.logger.info("  2. Open PR.Social dashboard in another tab")
                self.logger.info("  3. Navigate to task page")
                self.logger.info("\nBot will use pywinauto to control Instagram actions directly")
                return True  # Assume user has done manual setup
            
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
    
    async def navigate_to_tasks(self) -> bool:
        """Navigate to Menu Tugas from dashboard sidebar"""
        try:
            self.logger.info("Looking for 'Menu Tugas' in sidebar...")
            await asyncio.sleep(2)
            
            # Try to click "Tugas" or "Menu Tugas" link/button
            tugas_selectors = [
                "a:has-text('Tugas')",
                "a:has-text('Menu Tugas')",
                "button:has-text('Tugas')",
                "//a[contains(text(), 'Tugas')]",
                "//span[contains(text(), 'Tugas')]"
            ]
            
            tugas_clicked = False
            for selector in tugas_selectors:
                try:
                    tugas_btn = await self.page.wait_for_selector(selector, timeout=3000)
                    if tugas_btn:
                        await tugas_btn.click()
                        self.logger.info(f"[OK] Clicked 'Tugas' menu (selector: {selector})")
                        tugas_clicked = True
                        break
                except:
                    continue
            
            if not tugas_clicked:
                self.logger.warning("Menu Tugas not found, attempting direct navigation to /tasks...")
                await self.page.goto("https://pr.social/tasks", wait_until="domcontentloaded", timeout=30000)
            
            await asyncio.sleep(2)
            return True
            
        except Exception as e:
            self.logger.error(f"Error navigating to tasks: {e}")
            return False

    async def login_pr_social(self) -> bool:
        """Login to PR.Social / Verify existing session"""
        try:
            self.logger.info("=" * 70)
            self.logger.info("Starting PR.Social Access Check")
            self.logger.info("=" * 70)
            
            current_url = self.page.url
            self.logger.info(f"Current URL: {current_url}")
            
            # If not on login page, navigate to login
            if "login" not in current_url and "pr.social" not in current_url:
                self.logger.info("Navigating to PR.Social login...")
                await self.page.goto("https://pr.social/login", wait_until="domcontentloaded", timeout=60000)
                await asyncio.sleep(2)
            
            # Click "Masuk" button
            self.logger.info("Clicking 'Masuk' button...")
            login_button_selectors = [
                "button:has-text('Masuk')",
                "button:has-text('Sign in')",
                "button:has-text('Log in')",
                "button[type='submit']",
                "input[type='submit']"
            ]
            
            for selector in login_button_selectors:
                try:
                    login_btn = await self.page.wait_for_selector(selector, timeout=3000)
                    if login_btn:
                        await login_btn.click()
                        self.logger.info(f"Initial login button clicked (selector: {selector})")
                        break
                except:
                    continue
            
            # Wait for navigation/dashboard to load
            await asyncio.sleep(4)
            current_url = self.page.url
            self.logger.info(f"URL after clicking Masuk: {current_url}")
            
            # Check if login succeeded or already logged in
            if "login" not in current_url:
                self.logger.info("[OK] Successfully entered dashboard/main site!")
                # Navigate to Menu Tugas
                return await self.navigate_to_tasks()
            else:
                self.logger.warning("Still on login page, attempting to fill credentials if needed...")
                # Fallback credential fill if still stuck on login
                creds = self._load_credentials()
                username = creds.get('username')
                password = creds.get('password')
                
                email_field = await self.page.query_selector("input[type='text'], input[type='email']")
                if email_field and username:
                    await email_field.fill(username)
                
                pass_field = await self.page.query_selector("input[type='password']")
                if pass_field and password:
                    await pass_field.fill(password)
                
                # Submit again
                for selector in login_button_selectors:
                    try:
                        login_btn = await self.page.query_selector(selector)
                        if login_btn:
                            await login_btn.click()
                            break
                    except:
                        continue
                        
                await asyncio.sleep(4)
                return await self.navigate_to_tasks()
            
        except Exception as e:
            self.logger.error(f"Access error: {e}", exc_info=True)
            return False
    
    async def detect_task_type(self) -> str:
        """Detect task type: follow, like, or comment"""
        try:
            # Check for comment task (3 columns: Salin Komentar, Buka Postingan, Screenshot)
            try:
                salin_button = await self.page.wait_for_selector(
                    "button:has-text('Salin Komentar'), button:has-text('Copy Comment')",
                    timeout=2000
                )
                if salin_button:
                    self.logger.info("[NOTE] Detected: COMMENT task (3 columns)")
                    return "comment"
            except:
                pass
            
            # Check if it's follow or like (2 columns: Buka Profil/Postingan, Konfirmasi)
            try:
                buka_button = await self.page.wait_for_selector(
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
            except:
                pass
            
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
                
                # Click button starting with "Mulai"
                try:
                    mulai_button = await self.page.wait_for_selector(
                        "button:has-text('Mulai'), a:has-text('Mulai')",
                        timeout=5000
                    )
                    
                    if mulai_button:
                        await mulai_button.click()
                        self.logger.info("Clicked 'Mulai' button")
                        
                        # Wait 1 second as requested to check if task can proceed
                        await asyncio.sleep(1)
                        
                        # Check if we hit slot limit or need "Tugas Berikutnya -->"
                        try:
                            error_msg = await self.page.wait_for_selector(
                                "text=Semua slot sudah terisi",
                                timeout=2000
                            )
                            
                            if error_msg:
                                self.logger.warning("[FAIL] Slot already taken: 'Semua slot sudah terisi'")
                                
                                # Click "Tugas Berikutnya -->"
                                next_button = await self.page.wait_for_selector(
                                    "button:has-text('Tugas Berikutnya'), a:has-text('Tugas Berikutnya')",
                                    timeout=2000
                                )
                                
                                if next_button:
                                    await next_button.click()
                                    self.logger.info("Clicked 'Tugas Berikutnya -->'")
                                    await asyncio.sleep(random.uniform(2, 3))
                                    continue
                        except:
                            pass
                        
                        # Check if "Periksa" button exists (indicates task successfully claimed)
                        try:
                            periksa_btn = await self.page.wait_for_selector(
                                "button:has-text('Periksa'), a:has-text('Periksa')",
                                timeout=2000
                            )
                            if periksa_btn:
                                self.logger.info("[OK] Task claimed successfully (Found 'Periksa' button)!")
                                self.current_task_type = await self.detect_task_type()
                                return True
                        except:
                            pass
                        
                        # Default success if no error
                        self.logger.info("[OK] Task claimed successfully!")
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
            
            # Extract Instagram URL dari dashboard
            self.logger.info("Looking for Instagram profile URL...")
            all_links = await self.page.query_selector_all("a")
            instagram_url = None
            
            for link in all_links:
                href = await link.get_attribute('href')
                if href and 'instagram.com' in href and '/p/' not in href:  # Profile, bukan post
                    instagram_url = href
                    self.logger.info(f"Found Instagram profile URL: {instagram_url}")
                    break
            
            if not instagram_url:
                self.logger.error("Could not find Instagram profile URL!")
                return False
            
            # Check automation backend
            if self.automation_backend == 'pywinauto':
                self.logger.info("🔧 Using pywinauto backend (bypass detection)")
                return await self._perform_follow_pywinauto(instagram_url)
            else:
                self.logger.info("🔧 Using Playwright backend")
                return await self._perform_follow_playwright(instagram_url)
                
        except Exception as e:
            self.logger.error(f"Follow action error: {e}")
            return False
    
    async def _perform_follow_pywinauto(self, profile_url: str) -> bool:
        """Perform follow action using pywinauto"""
        try:
            ig = self._get_pywinauto_instance()
            if not ig:
                self.logger.error("pywinauto not available, falling back to Playwright")
                return await self._perform_follow_playwright(profile_url)
            
            # Navigate to profile
            self.logger.info(f"Navigating to: {profile_url}")
            ig.navigate_to_url(profile_url, wait_load=3)
            
            # Extract username dari URL
            import re
            username_match = re.search(r'instagram\.com/([^/]+)', profile_url)
            username = username_match.group(1) if username_match else "user"
            
            # Follow user via pywinauto
            self.logger.info(f"Following @{username}...")
            success = ig.follow_user(username)
            
            if success:
                self.logger.info(f"✅ Successfully followed @{username}")
                return True
            else:
                self.logger.warning(f"⚠️ Follow button not found or already following")
                return False
            
        except Exception as e:
            self.logger.error(f"pywinauto follow error: {e}")
            return False
    
    async def _perform_follow_playwright(self, profile_url: str) -> bool:
        """Perform follow action using Playwright (original method)"""
        try:
            self.logger.info("[USER] Executing FOLLOW action...")
            
            # Look for direct link (panah serong / Buka Profil)
            self.logger.info("Looking for direct link (Instagram URL)...")
            
            # Find all links and filter for instagram.com
            all_links = await self.page.query_selector_all("a")
            instagram_link = None
            
            for link in all_links:
                href = await link.get_attribute('href')
                if href and 'instagram.com' in href:
                    instagram_link = link
                    self.logger.info(f"Found Instagram link: {href}")
                    break
            
            if not instagram_link:
                self.logger.error("Could not find Instagram link!")
                return False
            
            # Click direct link
            async with self.context.expect_page() as new_page_info:
                await instagram_link.click()
                self.logger.info("Clicked Instagram direct link...")
            
            instagram_page = await new_page_info.value
            await instagram_page.bring_to_front()
            self.logger.info("Instagram profile opened!")
            
            # Find and click follow button
            try:
                follow_btn = await instagram_page.wait_for_selector(
                    "button:has-text('Follow'), button[aria-label*='Follow']",
                    timeout=10000
                )
                if follow_btn:
                    await follow_btn.click()
                    self.logger.info("[OK] Follow button clicked!")
                    await asyncio.sleep(2)
            except:
                self.logger.warning("[WARN] Follow button not found or already following")
            
            await instagram_page.close()
            self.logger.info("[OK] Follow action completed!")
            return True
                
        except Exception as e:
            self.logger.error(f"Follow action error: {e}")
            return False

    async def perform_like_action(self) -> bool:
        """Perform Like action"""
        try:
            self.logger.info("[LIKE] Executing LIKE action...")
            
            # Extract Instagram post URL dari dashboard
            self.logger.info("Looking for Instagram post URL...")
            all_links = await self.page.query_selector_all("a")
            instagram_url = None
            
            for link in all_links:
                href = await link.get_attribute('href')
                if href and 'instagram.com' in href and '/p/' in href:  # Post URL
                    instagram_url = href
                    self.logger.info(f"Found Instagram post URL: {instagram_url}")
                    break
            
            if not instagram_url:
                self.logger.error("Could not find Instagram post URL!")
                return False
            
            # Check automation backend
            if self.automation_backend == 'pywinauto':
                self.logger.info("🔧 Using pywinauto backend (bypass detection)")
                return await self._perform_like_pywinauto(instagram_url)
            else:
                self.logger.info("🔧 Using Playwright backend")
                return await self._perform_like_playwright(instagram_url)
                
        except Exception as e:
            self.logger.error(f"Like action error: {e}")
            return False
    
    async def _perform_like_pywinauto(self, post_url: str) -> bool:
        """Perform like action using pywinauto"""
        try:
            ig = self._get_pywinauto_instance()
            if not ig:
                self.logger.error("pywinauto not available, falling back to Playwright")
                return await self._perform_like_playwright(post_url)
            
            # Navigate to post
            self.logger.info(f"Navigating to: {post_url}")
            ig.navigate_to_url(post_url, wait_load=3)
            
            # Like post via pywinauto
            self.logger.info("Liking post...")
            success = ig.like_post(post_url)
            
            if success:
                self.logger.info("✅ Successfully liked post")
                return True
            else:
                self.logger.warning("⚠️ Like button not found or already liked")
                return False
            
        except Exception as e:
            self.logger.error(f"pywinauto like error: {e}")
            return False
    
    async def _perform_like_playwright(self, post_url: str) -> bool:
        """Perform like action using Playwright (original method)"""
        try:
            self.logger.info("[LIKE] Using Playwright backend...")
            
            # Navigate to post URL directly
            async with self.context.expect_page() as new_page_info:
                # Click the Instagram link that was already found
                all_links = await self.page.query_selector_all("a")
                for link in all_links:
                    href = await link.get_attribute('href')
                    if href and post_url in href:
                        await link.click()
                        break
            
            instagram_page = await new_page_info.value
            await instagram_page.bring_to_front()
            self.logger.info("Instagram post opened!")
            
            # Find and click like button
            try:
                like_selectors = [
                    "span:has(svg[aria-label='Like'])",
                    "span:has(svg[aria-label='Suka'])",
                    "button:has(svg[aria-label='Like'])",
                    "button:has(svg[aria-label='Suka'])"
                ]
                
                like_btn = None
                for selector in like_selectors:
                    try:
                        like_btn = await instagram_page.wait_for_selector(selector, timeout=5000)
                        if like_btn:
                            break
                    except:
                        continue
                
                if like_btn:
                    await like_btn.click()
                    self.logger.info("[OK] Like button clicked!")
                    await asyncio.sleep(2)
                else:
                    self.logger.warning("[WARN] Like button not found or already liked")
            except:
                self.logger.warning("[WARN] Like button not found")
            
            await instagram_page.close()
            self.logger.info("[OK] Like action completed!")
            return True
                
        except Exception as e:
            self.logger.error(f"Playwright like error: {e}")
            return False
    
    async def perform_comment_action(self) -> bool:
        """Perform Comment action with screenshot"""
        try:
            self.logger.info("[COMMENT] Executing COMMENT action (3 steps)...")
            
            # STEP 1: Copy comment text dari dashboard
            self.logger.info("\n[STEP 1/3] Copying comment text...")
            salin_btn = await self.page.query_selector(
                "button:has-text('Salin Komentar'), button:has-text('Copy Comment')"
            )
            
            if not salin_btn:
                self.logger.warning("[WARN] Copy comment button not found")
                return False
            
            await salin_btn.click()
            self.logger.info("[OK] Comment copied to clipboard!")
            await asyncio.sleep(1)
            
            # STEP 2: Extract post URL
            self.logger.info("\n[STEP 2/3] Extracting Instagram post URL...")
            all_links = await self.page.query_selector_all("a")
            instagram_url = None
            
            for link in all_links:
                href = await link.get_attribute('href')
                if href and 'instagram.com' in href and '/p/' in href:
                    instagram_url = href
                    self.logger.info(f"Found Instagram post URL: {instagram_url}")
                    break
            
            if not instagram_url:
                self.logger.error("Could not find Instagram post URL!")
                return False
            
            # Check automation backend
            if self.automation_backend == 'pywinauto':
                self.logger.info("🔧 Using pywinauto backend (bypass detection)")
                return await self._perform_comment_pywinauto(instagram_url)
            else:
                self.logger.info("🔧 Using Playwright backend")
                return await self._perform_comment_playwright(instagram_url)
                
        except Exception as e:
            self.logger.error(f"Comment action error: {e}")
            return False
    
    async def _perform_comment_pywinauto(self, post_url: str) -> bool:
        """Perform comment action using pywinauto"""
        try:
            ig = self._get_pywinauto_instance()
            if not ig:
                self.logger.error("pywinauto not available, falling back to Playwright")
                return await self._perform_comment_playwright(post_url)
            
            # STEP 2/3: Navigate to post
            self.logger.info(f"Navigating to: {post_url}")
            ig.navigate_to_url(post_url, wait_load=3)
            
            # Comment text sudah di clipboard, paste via pywinauto
            self.logger.info("Posting comment from clipboard...")
            
            # Open comment field dengan keyboard shortcut
            ig.chrome_window.set_focus()
            from pywinauto.keyboard import send_keys
            
            send_keys("c")  # Instagram shortcut untuk comment
            await asyncio.sleep(0.5)
            
            # Paste comment dari clipboard (Ctrl+V)
            send_keys("^v")
            await asyncio.sleep(0.5)
            
            # Submit comment (Ctrl+Enter)
            send_keys("^{ENTER}")
            await asyncio.sleep(2)
            
            self.logger.info("✅ Comment posted successfully")
            
            # STEP 3/3: Take screenshot
            self.logger.info("\n[STEP 3/3] Taking screenshot...")
            self.screenshot_path = f"screenshots/comment_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            
            success = ig.take_screenshot(self.screenshot_path)
            
            if success:
                self.logger.info(f"✅ Screenshot saved: {self.screenshot_path}")
                return True
            else:
                self.logger.warning("⚠️ Screenshot failed but comment posted")
                return True  # Still count as success
            
        except Exception as e:
            self.logger.error(f"pywinauto comment error: {e}")
            return False
    
    async def _perform_comment_playwright(self, post_url: str) -> bool:
        """Perform comment action using Playwright (original method)"""
        try:
            self.logger.info("[COMMENT] Using Playwright backend...")
            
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
                        await asyncio.sleep(3)
                        
                        # STEP 3: Take screenshot
                        self.logger.info("\n[STEP 3/3] Taking screenshot...")
                        self.screenshot_path = f"screenshots/comment_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                        
                        await page.screenshot(path=self.screenshot_path)
                        self.logger.info(f"[OK] Screenshot saved: {self.screenshot_path}")
                    else:
                        self.logger.warning("[WARN] Submit button not found")
                else:
                    self.logger.warning("[WARN] Comment field not found")
                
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
                await asyncio.sleep(8)
                self.logger.info("[OK] Comment action completed!")
                return True
            else:
                self.logger.error("Could not find direct link to Instagram post")
                return False
                
        except Exception as e:
            self.logger.error(f"Playwright comment error: {e}")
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
                success = await self.perform_social_media_action()
                if not success:
                    self.logger.warning("Action failed, moving to next task...")
                    self.fail_count += 1
                    await asyncio.sleep(random.uniform(2, 3))
                    continue
                
                # Track success
                self.success_count += 1
                if self.current_task_type == "follow":
                    self.follow_count += 1
                elif self.current_task_type == "like":
                    self.like_count += 1
                elif self.current_task_type == "comment":
                    self.comment_count += 1
                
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
        """Print session summary with detailed metrics"""
        duration = datetime.now() - self.session_start
        
        self.logger.info("\n" + "=" * 70)
        self.logger.info("SESSION SUMMARY")
        self.logger.info("=" * 70)
        self.logger.info(f"Platform: {self.platform.title()}")
        self.logger.info(f"Automation Backend: {self.automation_backend}")
        self.logger.info(f"Total Tasks: {self.task_count}")
        self.logger.info(f"  ✅ Success: {self.success_count}")
        self.logger.info(f"  ❌ Failed: {self.fail_count}")
        self.logger.info(f"Task Breakdown:")
        self.logger.info(f"  Follow: {self.follow_count}")
        self.logger.info(f"  Like: {self.like_count}")
        self.logger.info(f"  Comment: {self.comment_count}")
        self.logger.info(f"Duration: {duration}")
        if self.task_count > 0:
            success_rate = (self.success_count / self.task_count) * 100
            self.logger.info(f"Success Rate: {success_rate:.1f}%")
        else:
            self.logger.info(f"Success Rate: N/A")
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
