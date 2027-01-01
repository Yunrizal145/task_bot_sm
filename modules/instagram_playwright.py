"""
Instagram Automation dengan Playwright + Chromium
Browser automation untuk Instagram actions: like, follow, comment, etc
"""
import asyncio
import json
import os
from typing import Dict, List, Optional
from playwright.async_api import async_playwright, Page, Browser
from datetime import datetime

class InstagramPlaywright:
    """Instagram automation dengan Playwright"""
    
    def __init__(self, username: str, password: str, headless: bool = False, timeout_ms: int = 30000, 
                 use_cdp: bool = False, cdp_url: str = "http://localhost:9223"):
        self.username = username
        self.password = password
        self.headless = headless  # False = show browser, True = headless
        self.timeout_ms = timeout_ms  # Timeout untuk setiap action
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.session_file = "instagram_session.json"
        self.base_url = "https://www.instagram.com"
        
        # CDP Configuration
        self.use_cdp = use_cdp  # True = connect to existing Chrome via CDP
        self.cdp_url = cdp_url  # CDP endpoint (e.g., http://localhost:9223)
        self.should_close_browser = True  # False if using CDP (don't close user's Chrome)
        
    async def launch_browser(self):
        """Launch Chromium browser or connect via CDP"""
        
        self.playwright = await async_playwright().start()
        
        # Try CDP connection first if enabled
        if self.use_cdp:
            print(f"[INFO] Attempting to connect via CDP: {self.cdp_url}")
            try:
                self.browser = await self.playwright.chromium.connect_over_cdp(self.cdp_url)
                print(f"[OK] Connected to Chrome via CDP")
                
                # Use existing context (with cookies from Chrome profile)
                if len(self.browser.contexts) > 0:
                    self.context = self.browser.contexts[0]
                    print(f"[OK] Using existing context (with cookies from Chrome profile)")
                else:
                    print(f"[WARN] No existing context, creating new one (no cookies)")
                    self.context = await self.browser.new_context(
                        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                        viewport={"width": 1280, "height": 720}
                    )
                
                self.page = await self.context.new_page()
                self.page.set_default_timeout(self.timeout_ms)
                
                # Don't close browser when using CDP (it's user's Chrome)
                self.should_close_browser = False
                print(f"[OK] CDP mode active - browser will not be closed on exit")
                return self.browser
                
            except Exception as e:
                print(f"[WARN] CDP connection failed: {e}")
                print(f"[INFO] Falling back to launching new browser...")
        
        # Launch new browser (fallback or default)
        print(f"[INFO] Launching Chromium... (headless={self.headless})")
        self.browser = await self.playwright.chromium.launch(
            headless=self.headless,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
            ]
        )
        
        # Create context with user agent
        self.context = await self.browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 720}
        )
        
        self.page = await self.context.new_page()
        self.page.set_default_timeout(self.timeout_ms)
        
        # We launched it, so we should close it
        self.should_close_browser = True
        print(f"[OK] Browser launched")
        return self.browser
    
    async def login(self) -> bool:
        """Login ke Instagram"""
        try:
            print(f"\n[INFO] Navigating to Instagram login page...")
            await self.page.goto(f"{self.base_url}/accounts/login/", wait_until="networkidle")
            
            # Wait for login form
            await self.page.wait_for_selector("input[name='username']", timeout=10000)
            print(f"[OK] Login form loaded")
            
            # Input credentials
            print(f"[INFO] Entering credentials...")
            await self.page.fill("input[name='username']", self.username)
            await asyncio.sleep(0.5)
            await self.page.fill("input[name='password']", self.password)
            
            # Click login button
            await self.page.click("button[type='button']:has-text('Log in')")
            
            # Wait for redirect or 2FA
            print(f"[INFO] Waiting for login response (timeout: {self.timeout_ms}ms)...")
            await asyncio.sleep(5)
            
            # Check if login successful
            current_url = self.page.url
            if "accounts/login" not in current_url:
                print(f"[OK] Login successful! Current URL: {current_url}")
                await asyncio.sleep(3)  # Wait for page to fully load
                return True
            else:
                print(f"[WARN] Still on login page. May need 2FA or other verification.")
                # Take screenshot for debugging
                await self.page.screenshot(path="login_debug.png")
                print(f"[INFO] Screenshot saved: login_debug.png")
                return False
                
        except asyncio.TimeoutError:
            print(f"[ERR] Login timeout after {self.timeout_ms}ms")
            return False
        except Exception as e:
            print(f"[ERR] Login failed: {e}")
            return False
    
    async def get_profile_info(self) -> Dict:
        """Get current user profile info"""
        try:
            print(f"\n[INFO] Fetching profile info...")
            
            # Navigate to profile
            await self.page.goto(f"{self.base_url}/{self.username}/", wait_until="networkidle", timeout=15000)
            await asyncio.sleep(2)
            
            # Extract profile info
            followers = await self.page.text_content("//button[contains(text(), 'followers')]") or "N/A"
            following = await self.page.text_content("//button[contains(text(), 'following')]") or "N/A"
            posts = await self.page.text_content("//button[contains(text(), 'posts')]") or "N/A"
            
            profile_info = {
                "username": self.username,
                "followers": followers,
                "following": following,
                "posts": posts,
                "url": self.page.url,
                "timestamp": datetime.now().isoformat()
            }
            
            print(f"[OK] Profile Info: {profile_info}")
            return profile_info
            
        except Exception as e:
            print(f"[ERR] Failed to get profile info: {e}")
            return {}
    
    async def like_post(self, post_url: str) -> bool:
        """Like a specific post"""
        try:
            print(f"\n[INFO] Navigating to post: {post_url}")
            await self.page.goto(post_url, wait_until="networkidle", timeout=15000)
            await asyncio.sleep(2)
            
            # Find and click like button
            like_button = await self.page.query_selector("//svg[@aria-label='Like']/..")
            if like_button:
                await like_button.click()
                print(f"[OK] Post liked!")
                await asyncio.sleep(2)
                return True
            else:
                print(f"[WARN] Like button not found")
                return False
                
        except Exception as e:
            print(f"[ERR] Failed to like post: {e}")
            return False
    
    async def follow_user(self, target_username: str) -> bool:
        """Follow a user"""
        try:
            print(f"\n[INFO] Navigating to @{target_username}")
            await self.page.goto(f"{self.base_url}/{target_username}/", wait_until="networkidle", timeout=15000)
            await asyncio.sleep(2)
            
            # Find follow button
            follow_button = await self.page.query_selector("//button:has-text('Follow')")
            if follow_button:
                await follow_button.click()
                print(f"[OK] Followed @{target_username}")
                await asyncio.sleep(2)
                return True
            else:
                print(f"[WARN] Follow button not found (may already be following)")
                return False
                
        except Exception as e:
            print(f"[ERR] Failed to follow user: {e}")
            return False
    
    async def close(self):
        """Close browser and context"""
        if self.browser:
            await self.context.close()
            # Only close browser if we launched it (not CDP)
            if self.should_close_browser:
                await self.browser.close()
                print(f"[OK] Browser closed")
            else:
                print(f"[OK] Context closed (browser not closed - CDP mode)")
            await self.playwright.stop()


async def test_instagram_automation():
    """Test Instagram automation workflow"""
    
    # Load credentials
    if not os.path.exists("config.json"):
        print("[ERR] config.json not found")
        return
    
    with open("config.json") as f:
        config = json.load(f)
    
    ig_username = config.get("instagram", {}).get("username")
    ig_password = config.get("instagram", {}).get("password")
    
    if not ig_username or not ig_password:
        print("[ERR] Instagram credentials not found in config.json")
        return
    
    print("=" * 70)
    print("INSTAGRAM AUTOMATION TEST - Playwright + Chromium")
    print("=" * 70)
    print(f"Username: {ig_username}")
    print(f"Headless: False (Browser will be visible)")
    print(f"Timeout: 30000ms (30 seconds per action)")
    print("=" * 70)
    
    # Initialize automation
    ig = InstagramPlaywright(
        username=ig_username,
        password=ig_password,
        headless=False,  # Show browser
        timeout_ms=30000,  # 30 second timeout
        use_cdp=os.environ.get("IG_USE_CDP", "0") == "1",  # Set env var IG_USE_CDP=1 to use CDP
        cdp_url=os.environ.get("IG_CDP_URL", "http://localhost:9223")
    )
    
    try:
        # Launch browser
        await ig.launch_browser()
        
        # Test 1: Login
        print("\n[TEST 1] Login to Instagram...")
        if await ig.login():
            print("[PASS] Login successful")
        else:
            print("[FAIL] Login failed")
            return
        
        # Test 2: Get profile info
        print("\n[TEST 2] Get profile information...")
        profile = await ig.get_profile_info()
        if profile:
            print(f"[PASS] Profile loaded: {profile}")
        else:
            print("[WARN] Could not load profile info")
        
        # Test 3: Navigate to Instagram explore (optional demo)
        print("\n[TEST 3] Navigate to Explore page...")
        try:
            await ig.page.goto("https://www.instagram.com/explore/", wait_until="networkidle", timeout=15000)
            print("[OK] Explore page loaded")
            await asyncio.sleep(3)
        except Exception as e:
            print(f"[WARN] Could not load explore: {e}")
        
        print("\n" + "=" * 70)
        print("INSTAGRAM AUTOMATION TEST COMPLETE")
        print("=" * 70)
        print("\nBrowser will close in 5 seconds...")
        await asyncio.sleep(5)
        
    except Exception as e:
        print(f"[ERR] Test failed: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        await ig.close()


if __name__ == "__main__":
    asyncio.run(test_instagram_automation())
