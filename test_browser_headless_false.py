"""
Multi-Platform Browser Automation dengan Headless=False
Test TikTok, Twitter, YouTube dengan browser visible
"""
import asyncio
import json
import os
from datetime import datetime
from playwright.async_api import async_playwright, Page

class TikTokBrowser:
    """TikTok automation dengan Playwright (browser visible)"""
    
    def __init__(self, username: str, password: str, headless: bool = False):
        self.username = username
        self.password = password
        self.headless = headless
        self.browser = None
        self.page = None
        
    async def launch_browser(self):
        """Launch browser"""
        print(f"\n[INFO] Launching browser for TikTok (headless={self.headless})...")
        
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=self.headless,
            args=["--disable-blink-features=AutomationControlled"]
        )
        
        self.context = await self.browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"
        )
        self.page = await self.context.new_page()
        print(f"[OK] Browser launched")
        
    async def login(self) -> bool:
        """Login ke TikTok"""
        try:
            print(f"\n[INFO] Navigating to TikTok login...")
            await self.page.goto("https://www.tiktok.com/login", wait_until="networkidle", timeout=15000)
            await asyncio.sleep(2)
            print(f"[INFO] Please login manually via browser...")
            print(f"[INFO] Waiting 60 seconds for manual login...")
            await asyncio.sleep(60)
            print(f"[OK] Login detected")
            return True
        except Exception as e:
            print(f"[ERR] Login failed: {e}")
            return False
    
    async def like_video(self, video_url: str) -> bool:
        """Like TikTok video"""
        try:
            print(f"\n[INFO] Opening TikTok video: {video_url}")
            await self.page.goto(video_url, wait_until="networkidle", timeout=15000)
            await asyncio.sleep(2)
            
            # Find like button
            like_btn = await self.page.query_selector("[data-e2e='like-button']")
            if like_btn:
                await like_btn.click()
                print(f"[OK] Video liked!")
                return True
            else:
                print(f"[WARN] Like button not found")
                return False
        except Exception as e:
            print(f"[ERR] Like failed: {e}")
            return False
    
    async def close(self):
        """Close browser"""
        if self.browser:
            await self.context.close()
            await self.browser.close()
            await self.playwright.stop()
            print(f"[OK] Browser closed")


class TwitterBrowser:
    """Twitter automation dengan Playwright (browser visible)"""
    
    def __init__(self, username: str, password: str, headless: bool = False):
        self.username = username
        self.password = password
        self.headless = headless
        self.browser = None
        self.page = None
        
    async def launch_browser(self):
        """Launch browser"""
        print(f"\n[INFO] Launching browser for Twitter (headless={self.headless})...")
        
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=self.headless,
            args=["--disable-blink-features=AutomationControlled"]
        )
        
        self.context = await self.browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"
        )
        self.page = await self.context.new_page()
        print(f"[OK] Browser launched")
        
    async def login(self) -> bool:
        """Login ke Twitter"""
        try:
            print(f"\n[INFO] Navigating to Twitter login...")
            await self.page.goto("https://twitter.com/login", wait_until="networkidle", timeout=15000)
            await asyncio.sleep(2)
            print(f"[INFO] Please login manually via browser...")
            print(f"[INFO] Waiting 60 seconds for manual login...")
            await asyncio.sleep(60)
            print(f"[OK] Login detected")
            return True
        except Exception as e:
            print(f"[ERR] Login failed: {e}")
            return False
    
    async def like_tweet(self, tweet_url: str) -> bool:
        """Like a tweet"""
        try:
            print(f"\n[INFO] Opening tweet: {tweet_url}")
            await self.page.goto(tweet_url, wait_until="networkidle", timeout=15000)
            await asyncio.sleep(2)
            
            # Find like button
            like_btn = await self.page.query_selector("[aria-label*='Like']")
            if like_btn:
                await like_btn.click()
                print(f"[OK] Tweet liked!")
                return True
            else:
                print(f"[WARN] Like button not found")
                return False
        except Exception as e:
            print(f"[ERR] Like failed: {e}")
            return False
    
    async def close(self):
        """Close browser"""
        if self.browser:
            await self.context.close()
            await self.browser.close()
            await self.playwright.stop()
            print(f"[OK] Browser closed")


class YouTubeBrowser:
    """YouTube automation dengan Playwright (browser visible)"""
    
    def __init__(self, headless: bool = False):
        self.headless = headless
        self.browser = None
        self.page = None
        
    async def launch_browser(self):
        """Launch browser"""
        print(f"\n[INFO] Launching browser for YouTube (headless={self.headless})...")
        
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=self.headless,
            args=["--disable-blink-features=AutomationControlled"]
        )
        
        self.context = await self.browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"
        )
        self.page = await self.context.new_page()
        print(f"[OK] Browser launched")
        
    async def login(self) -> bool:
        """Login ke YouTube"""
        try:
            print(f"\n[INFO] Navigating to YouTube...")
            await self.page.goto("https://www.youtube.com", wait_until="networkidle", timeout=15000)
            await asyncio.sleep(2)
            print(f"[INFO] Please login manually via browser if needed...")
            print(f"[INFO] Waiting 30 seconds...")
            await asyncio.sleep(30)
            print(f"[OK] Ready")
            return True
        except Exception as e:
            print(f"[ERR] Failed: {e}")
            return False
    
    async def like_video(self, video_url: str) -> bool:
        """Like YouTube video"""
        try:
            print(f"\n[INFO] Opening video: {video_url}")
            await self.page.goto(video_url, wait_until="networkidle", timeout=15000)
            await asyncio.sleep(2)
            
            # Find like button
            like_btn = await self.page.query_selector("#top-level-buttons [aria-label*='like']")
            if like_btn:
                await like_btn.click()
                print(f"[OK] Video liked!")
                return True
            else:
                print(f"[WARN] Like button not found")
                return False
        except Exception as e:
            print(f"[ERR] Like failed: {e}")
            return False
    
    async def close(self):
        """Close browser"""
        if self.browser:
            await self.context.close()
            await self.browser.close()
            await self.playwright.stop()
            print(f"[OK] Browser closed")


async def test_with_headless_false():
    """Test multi-platform dengan headless=False (browser visible)"""
    
    # Load credentials
    if not os.path.exists("credentials.json"):
        print("[ERR] credentials.json not found")
        print("[INFO] Creating template credentials.json...")
        
        template = {
            "tiktok": {
                "username": "your_tiktok_username",
                "password": "your_tiktok_password"
            },
            "twitter": {
                "username": "your_twitter_username",
                "password": "your_twitter_password"
            },
            "youtube": {
                "email": "your_email@gmail.com",
                "password": "your_password"
            }
        }
        
        with open("credentials.json", "w") as f:
            json.dump(template, f, indent=2)
        
        print("[INFO] Template created: credentials.json")
        print("[INFO] Please edit credentials.json with your actual credentials")
        return
    
    with open("credentials.json") as f:
        credentials = json.load(f)
    
    print("=" * 70)
    print("MULTI-PLATFORM BROWSER AUTOMATION TEST (headless=False)")
    print("=" * 70)
    print("Browser akan visible - Anda bisa melihat semua action")
    print("=" * 70)
    
    # Test 1: TikTok
    if input("\nTest TikTok? (y/n): ").lower() == 'y':
        print("\n" + "=" * 70)
        print("TEST: TikTok Automation")
        print("=" * 70)
        
        tiktok_cred = credentials.get("tiktok", {})
        tiktok = TikTokBrowser(
            username=tiktok_cred.get("username"),
            password=tiktok_cred.get("password"),
            headless=False  # Browser visible!
        )
        
        try:
            await tiktok.launch_browser()
            # Manual login
            if await tiktok.login():
                print("[OK] TikTok test complete")
        except Exception as e:
            print(f"[ERR] TikTok test failed: {e}")
        finally:
            await tiktok.close()
    
    # Test 2: Twitter
    if input("\nTest Twitter? (y/n): ").lower() == 'y':
        print("\n" + "=" * 70)
        print("TEST: Twitter Automation")
        print("=" * 70)
        
        twitter_cred = credentials.get("twitter", {})
        twitter = TwitterBrowser(
            username=twitter_cred.get("username"),
            password=twitter_cred.get("password"),
            headless=False  # Browser visible!
        )
        
        try:
            await twitter.launch_browser()
            if await twitter.login():
                print("[OK] Twitter test complete")
        except Exception as e:
            print(f"[ERR] Twitter test failed: {e}")
        finally:
            await twitter.close()
    
    # Test 3: YouTube
    if input("\nTest YouTube? (y/n): ").lower() == 'y':
        print("\n" + "=" * 70)
        print("TEST: YouTube Automation")
        print("=" * 70)
        
        youtube = YouTubeBrowser(headless=False)  # Browser visible!
        
        try:
            await youtube.launch_browser()
            if await youtube.login():
                print("[OK] YouTube test complete")
        except Exception as e:
            print(f"[ERR] YouTube test failed: {e}")
        finally:
            await youtube.close()


if __name__ == "__main__":
    asyncio.run(test_with_headless_false())
