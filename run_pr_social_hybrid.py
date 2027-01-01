"""
PR.Social Bot - Hybrid Mode (Proper Implementation)
- Playwright (new Chromium) untuk PR.Social dashboard
- pywinauto (existing Chrome) untuk Instagram actions
"""
import asyncio
import time
import logging
import json
import os
from datetime import datetime
from playwright.async_api import async_playwright, Browser, Page
from modules.instagram_pywinauto import InstagramPywinauto

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("PRSocialHybrid")


class PRSocialBotHybrid:
    """PR.Social bot dengan hybrid approach yang proper"""
    
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.page = None
        self.ig_pywinauto = None
        
        self.task_count = 0
        self.success_count = 0
        self.fail_count = 0
        self.follow_count = 0
        self.like_count = 0
        self.comment_count = 0
        
        self.current_task_type = None
        self.screenshot_path = None
        self.config_file = "config.json"
    
    def load_credentials(self):
        """Load PR.Social credentials from config.json"""
        if not os.path.exists(self.config_file):
            logger.warning(f"{self.config_file} not found")
            return None
        
        try:
            with open(self.config_file) as f:
                config = json.load(f)
            
            pr_social = config.get('pr_social')
            if not pr_social:
                logger.warning("pr_social key not found in config.json")
                return None
            
            return pr_social
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            return None
    
    async def setup(self) -> bool:
        """Setup bot"""
        print("\n" + "=" * 70)
        print("  PR.SOCIAL BOT - Hybrid Mode (Proper)")
        print("  Dashboard: Playwright (new Chromium)")
        print("  Instagram: pywinauto (existing Chrome)")
        print("=" * 70 + "\n")
        
        print("📋 REQUIREMENTS:\n")
        print("1. Instagram Chrome sudah login:")
        print("   • Buka Chrome biasa (TANPA --remote-debugging-port)")
        print("   • Login Instagram (instagram.com)")
        print("   • Biarkan Chrome terbuka\n")
        
        print("2. Bot akan:")
        print("   • Launch Chromium baru untuk PR.Social dashboard")
        print("   • Gunakan existing Chrome untuk Instagram actions\n")
        
        confirm = input("Instagram sudah login di Chrome biasa? (y/n): ").strip().lower()
        
        if confirm != 'y':
            print("❌ Login Instagram di Chrome biasa dulu!\n")
            return False
        
        try:
            # Setup Instagram pywinauto
            logger.info("Setting up Instagram pywinauto...")
            self.ig_pywinauto = InstagramPywinauto()
            
            if not self.ig_pywinauto.is_chrome_running():
                logger.error("Chrome not running!")
                return False
            
            if not self.ig_pywinauto.connect_to_chrome():
                logger.error("Cannot connect to Chrome!")
                return False
            
            logger.info("✅ Connected to existing Chrome for Instagram")
            
            # Setup Playwright for dashboard
            logger.info("Launching Chromium for PR.Social dashboard...")
            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(headless=False)
            self.page = await self.browser.new_page()
            
            logger.info("✅ Chromium launched for dashboard")
            logger.info("✅ Setup complete!\n")
            
            return True
            
        except Exception as e:
            logger.error(f"Setup error: {e}")
            return False
    
    async def login_pr_social(self, email: str = None, password: str = None) -> bool:
        """Login to PR.Social with FASTEST auto-login (3 second burst - beat captcha)"""
        try:
            # Try load from config.json if not provided
            if not email or not password:
                creds = self.load_credentials()
                if creds:
                    email = creds.get('username') or creds.get('email')
                    password = creds.get('password')
                    logger.info("✅ Loaded credentials from config.json")
                else:
                    logger.error("No credentials provided and config.json not found!")
                    return False
            
            logger.info("🚀 ULTRA-FAST LOGIN STRATEGY (beat 5s captcha window)...")
            
            # Step 1: Navigate to login page
            logger.info("Step 1: Navigating to PR.Social login page...")
            await self.page.goto("https://pr.social/login", timeout=30000, wait_until="domcontentloaded")
            
            # Step 2: Refresh page untuk clean state
            logger.info("Step 2: Refreshing page (clean state)...")
            await self.page.reload(wait_until="domcontentloaded", timeout=10000)
            await asyncio.sleep(0.5)  # Brief wait for DOM ready
            
            logger.info("⚡ BURST PHASE (3 seconds to complete all fields)...")
            burst_start = time.time()
            
            # Step 3: Fill email IMMEDIATELY
            email_selectors = [
                "input[type='email']",
                "input[name='email']",
                "input[name='username']",
                "input[placeholder*='Email']",
                "input[placeholder*='email']",
                "input[placeholder*='nama']",
                "input[id*='email']",
                "input[id*='username']"
            ]
            
            email_filled = False
            for selector in email_selectors:
                try:
                    email_input = await self.page.query_selector(selector)
                    if email_input:
                        await email_input.click()  # Focus input
                        await email_input.type(email, delay=10)  # Type with minimal delay
                        logger.info(f"✅ Email filled ({(time.time()-burst_start):.1f}s)")
                        email_filled = True
                        break
                except:
                    continue
            
            if not email_filled:
                # Fallback: find by label text
                try:
                    all_inputs = await self.page.query_selector_all("input[type='text'], input:not([type])")
                    if all_inputs and len(all_inputs) > 0:
                        await all_inputs[0].click()
                        await all_inputs[0].type(email, delay=10)
                        logger.info(f"✅ Email filled - fallback ({(time.time()-burst_start):.1f}s)")
                        email_filled = True
                except:
                    pass
            
            if not email_filled:
                logger.error("Email input not found!")
                return False
            
            # Step 4: Fill password IMMEDIATELY (no sleep between)
            password_selectors = [
                "input[type='password']",
                "input[name='password']",
                "input[placeholder*='password']",
                "input[placeholder*='Password']",
                "input[placeholder*='kata sandi']",
                "input[placeholder*='Kata sandi']",
                "input[id*='password']"
            ]
            
            password_filled = False
            for selector in password_selectors:
                try:
                    password_input = await self.page.query_selector(selector)
                    if password_input:
                        await password_input.click()  # Focus input
                        await password_input.type(password, delay=10)  # Type with minimal delay
                        logger.info(f"✅ Password filled ({(time.time()-burst_start):.1f}s)")
                        password_filled = True
                        break
                except:
                    continue
            
            if not password_filled:
                logger.error("Password input not found!")
                return False
            
            # Step 5: Click login button IMMEDIATELY (no delays!)
            login_selectors = [
                "button[type='submit']",
                "button:has-text('Masuk')",
                "button:has-text('Sign in')",
                "button:has-text('Login')",
                "button:has-text('Log in')",
                "input[type='submit']",
                "button[type='button']:has-text('Masuk')",
                "button:has-text('Sign In')"
            ]
            
            login_clicked = False
            for selector in login_selectors:
                try:
                    button = await self.page.query_selector(selector)
                    if button:
                        await button.click()
                        burst_elapsed = time.time() - burst_start
                        logger.info(f"✅ Sign in clicked ({burst_elapsed:.1f}s - BEAT CAPTCHA!) 🎯")
                        login_clicked = True
                        break
                except:
                    continue
            
            if not login_clicked:
                # Fallback: press Enter on password field
                try:
                    await self.page.keyboard.press("Enter")
                    burst_elapsed = time.time() - burst_start
                    logger.info(f"✅ Pressed Enter to submit ({burst_elapsed:.1f}s - BEAT CAPTCHA!) 🎯")
                    login_clicked = True
                except:
                    pass
            
            if not login_clicked:
                logger.error("Login button not found!")
                return False
            
            # Step 6: Wait for navigation to dashboard
            logger.info("⏳ Waiting for dashboard navigation...")
            try:
                await self.page.wait_for_url("**/dashboard**", timeout=15000)
                logger.info("✅ Login successful - beat the captcha! 🎉")
                return True
            except:
                # Check if still on login page
                current_url = self.page.url
                if "login" in current_url:
                    logger.warning("⚠️ Still on login page - captcha might have appeared")
                    logger.info("⏳ Waiting for manual captcha solve (30 seconds)...")
                    
                    try:
                        await self.page.wait_for_url("**/dashboard**", timeout=30000)
                        logger.info("✅ Login successful after manual captcha! 🎉")
                        return True
                    except:
                        logger.error("❌ Login failed - captcha blocking")
                        return False
                else:
                    logger.info("✅ Login successful! 🎉")
                    return True
            
        except Exception as e:
            logger.error(f"Login error: {e}")
            return False
    
    async def find_and_claim_task(self) -> bool:
        """Find and claim task"""
        try:
            logger.info("Looking for task button...")
            
            # Wait for "Mulai" button
            mulai_selectors = [
                "button:has-text('Mulai')",
                "button:has-text('Start')",
                "a:has-text('Mulai')"
            ]
            
            for selector in mulai_selectors:
                try:
                    button = await self.page.wait_for_selector(selector, timeout=5000)
                    if button:
                        await button.click()
                        logger.info("✅ Task claimed!")
                        await asyncio.sleep(2)
                        return True
                except:
                    continue
            
            logger.warning("Mulai button not found")
            return False
            
        except Exception as e:
            logger.error(f"Claim task error: {e}")
            return False
    
    async def detect_task_type(self) -> str:
        """Detect task type: follow, like, comment"""
        try:
            logger.info("Detecting task type...")
            
            # Check for "Salin Komentar" = comment task
            salin_btn = await self.page.query_selector("button:has-text('Salin Komentar')")
            if salin_btn:
                logger.info("Task type: COMMENT")
                return "comment"
            
            # Check for "Buka Postingan" = like task
            buka_btn = await self.page.query_selector("button:has-text('Buka Postingan')")
            if buka_btn:
                logger.info("Task type: LIKE")
                return "like"
            
            # Default = follow
            logger.info("Task type: FOLLOW")
            return "follow"
            
        except Exception as e:
            logger.warning(f"Detect task error: {e}, defaulting to follow")
            return "follow"
    
    async def extract_instagram_url(self) -> str:
        """Extract Instagram URL from dashboard"""
        try:
            logger.info("Extracting Instagram URL...")
            
            all_links = await self.page.query_selector_all("a")
            
            for link in all_links:
                href = await link.get_attribute('href')
                if href and 'instagram.com' in href:
                    logger.info(f"Found URL: {href}")
                    return href
            
            logger.error("Instagram URL not found!")
            return ""
            
        except Exception as e:
            logger.error(f"Extract URL error: {e}")
            return ""
    
    async def perform_follow(self, profile_url: str) -> bool:
        """Execute follow action"""
        try:
            logger.info(f"Executing FOLLOW: {profile_url}")
            
            username = profile_url.rstrip('/').split('/')[-1]
            success = self.ig_pywinauto.follow_user(username)
            
            if success:
                self.success_count += 1
                self.follow_count += 1
                logger.info("✅ Follow successful")
            else:
                self.fail_count += 1
                logger.warning("⚠️ Follow failed")
            
            return success
            
        except Exception as e:
            logger.error(f"Follow error: {e}")
            self.fail_count += 1
            return False
    
    async def perform_like(self, post_url: str) -> bool:
        """Execute like action"""
        try:
            logger.info(f"Executing LIKE: {post_url}")
            
            success = self.ig_pywinauto.like_post(post_url)
            
            if success:
                self.success_count += 1
                self.like_count += 1
                logger.info("✅ Like successful")
            else:
                self.fail_count += 1
                logger.warning("⚠️ Like failed")
            
            return success
            
        except Exception as e:
            logger.error(f"Like error: {e}")
            self.fail_count += 1
            return False
    
    async def perform_comment(self, post_url: str) -> bool:
        """Execute comment action"""
        try:
            logger.info("Executing COMMENT...")
            
            # Step 1: Copy comment from dashboard
            salin_btn = await self.page.query_selector("button:has-text('Salin Komentar')")
            if salin_btn:
                await salin_btn.click()
                logger.info("✅ Comment copied to clipboard")
                await asyncio.sleep(1)
            else:
                logger.error("Salin Komentar button not found!")
                return False
            
            # Step 2: Post comment via pywinauto (will paste from clipboard)
            logger.info(f"Posting comment to: {post_url}")
            
            # Navigate to post
            self.ig_pywinauto.navigate_to_url(post_url, wait_load=3)
            
            # Comment via keyboard (clipboard already has text)
            self.ig_pywinauto.chrome_window.set_focus()
            from pywinauto.keyboard import send_keys
            
            send_keys("c")  # Open comment field
            await asyncio.sleep(0.5)
            send_keys("^v")  # Paste from clipboard
            await asyncio.sleep(0.5)
            send_keys("^{ENTER}")  # Submit
            await asyncio.sleep(2)
            
            # Step 3: Take screenshot
            self.screenshot_path = f"screenshots/comment_{int(time.time())}.png"
            self.ig_pywinauto.take_screenshot(self.screenshot_path)
            
            self.success_count += 1
            self.comment_count += 1
            logger.info("✅ Comment successful")
            return True
            
        except Exception as e:
            logger.error(f"Comment error: {e}")
            self.fail_count += 1
            return False
    
    async def verify_task(self) -> bool:
        """Verify task in dashboard"""
        try:
            logger.info("Verifying task...")
            
            verify_selectors = [
                "button:has-text('Check')",
                "button:has-text('Verify')",
                "button:has-text('Cek')"
            ]
            
            for selector in verify_selectors:
                try:
                    button = await self.page.wait_for_selector(selector, timeout=3000)
                    if button:
                        await button.click()
                        logger.info("✅ Task verified")
                        await asyncio.sleep(2)
                        return True
                except:
                    continue
            
            logger.warning("Verify button not found")
            return False
            
        except Exception as e:
            logger.error(f"Verify error: {e}")
            return False
    
    async def next_task(self) -> bool:
        """Move to next task"""
        try:
            next_btn = await self.page.query_selector("button:has-text('Berikutnya')")
            if next_btn:
                await next_btn.click()
                await asyncio.sleep(2)
                return True
            return False
        except:
            return False
    
    async def run_task_loop(self, num_tasks: int = 10):
        """Main task loop"""
        print("\n" + "=" * 70)
        print(f"STARTING TASK LOOP ({num_tasks} tasks)")
        print("=" * 70 + "\n")
        
        for i in range(num_tasks):
            self.task_count += 1
            print(f"\n{'─' * 70}")
            print(f"Task #{self.task_count}")
            print(f"{'─' * 70}\n")
            
            try:
                # Claim task
                if not await self.find_and_claim_task():
                    logger.warning("Could not claim task")
                    continue
                
                # Detect task type
                self.current_task_type = await self.detect_task_type()
                
                # Extract Instagram URL
                insta_url = await self.extract_instagram_url()
                if not insta_url:
                    logger.error("Could not extract Instagram URL")
                    continue
                
                # Execute action
                success = False
                if self.current_task_type == "follow":
                    success = await self.perform_follow(insta_url)
                elif self.current_task_type == "like":
                    success = await self.perform_like(insta_url)
                elif self.current_task_type == "comment":
                    success = await self.perform_comment(insta_url)
                
                # Verify if success
                if success:
                    await self.verify_task()
                
                # Next task
                await self.next_task()
                
                await asyncio.sleep(2)
                
            except Exception as e:
                logger.error(f"Task loop error: {e}")
                self.fail_count += 1
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print session summary"""
        print(f"\n{'=' * 70}")
        print("SESSION SUMMARY")
        print(f"{'=' * 70}")
        print(f"Total Tasks: {self.task_count}")
        print(f"  ✅ Success: {self.success_count}")
        print(f"  ❌ Failed: {self.fail_count}")
        print(f"Task Breakdown:")
        print(f"  Follow: {self.follow_count}")
        print(f"  Like: {self.like_count}")
        print(f"  Comment: {self.comment_count}")
        if self.task_count > 0:
            success_rate = (self.success_count / self.task_count) * 100
            print(f"Success Rate: {success_rate:.1f}%")
        print(f"{'=' * 70}\n")
    
    async def cleanup(self):
        """Cleanup resources"""
        try:
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
            logger.info("Cleanup complete")
        except:
            pass


async def main():
    """Main entry point"""
    bot = PRSocialBotHybrid()
    
    try:
        if not await bot.setup():
            print("❌ Setup failed")
            return
        
        # Try load from config.json first
        creds = bot.load_credentials()
        
        if creds:
            email = creds.get('username') or creds.get('email')
            password = creds.get('password')
            print(f"\n✅ Loaded credentials from config.json")
            print(f"   Email: {email[:3]}***{email[-10:] if len(email) > 13 else ''}")
        else:
            # Manual input if config.json not found
            print("\n⚠️  config.json not found")
            print("📧 PR.Social Login Credentials:")
            email = input("Email: ").strip()
            password = input("Password: ").strip()
            
            if not email or not password:
                print("❌ Email and password required!")
                return
        
        print("\n⚡ Starting FAST auto-login (racing against captcha)...\n")
        
        if not await bot.login_pr_social(email, password):
            print("❌ Login failed")
            return
        
        num_tasks = int(input("\nHow many tasks? (default 10): ").strip() or "10")
        
        await bot.run_task_loop(num_tasks)
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Stopped by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await bot.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
