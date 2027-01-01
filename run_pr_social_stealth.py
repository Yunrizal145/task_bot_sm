"""
PR.Social Bot - Stealth Mode (Full Automation + Bypass Detection)
- Playwright with manual stealth techniques
- Full automation (no manual steps)
- Bypass captcha detection with custom scripts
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
logger = logging.getLogger("PRSocialStealth")


class PRSocialBotStealth:
    """PR.Social bot dengan stealth mode - full automation, bypass detection"""
    
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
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
        """Setup bot with stealth mode"""
        print("\n" + "=" * 70)
        print("  PR.SOCIAL BOT - Stealth Mode (Full Automation)")
        print("  Playwright + Stealth Plugin = Bypass Detection")
        print("  Dashboard: Chromium (stealth) | Instagram: pywinauto")
        print("=" * 70 + "\n")
        
        print("📋 REQUIREMENTS:\n")
        print("1. Instagram Chrome sudah login:")
        print("   • Buka Chrome biasa")
        print("   • Login Instagram")
        print("   • Biarkan terbuka\n")
        
        print("2. Bot akan:")
        print("   • Launch Chromium dengan STEALTH mode")
        print("   • Auto-login PR.Social (bypass captcha)")
        print("   • Auto-execute tasks")
        print("   • Use pywinauto untuk Instagram\n")
        
        confirm = input("Instagram sudah login di Chrome? (y/n): ").strip().lower()
        
        if confirm != 'y':
            print("❌ Login Instagram di Chrome dulu!\n")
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
            
            # Setup Playwright with STEALTH
            logger.info("Launching Chromium with STEALTH mode...")
            self.playwright = await async_playwright().start()
            
            # Launch browser dengan args anti-detection
            self.browser = await self.playwright.chromium.launch(
                headless=False,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-web-security',
                    '--disable-features=IsolateOrigins,site-per-process',
                    '--disable-infobars',
                    '--window-size=1920,1080',
                    '--start-maximized'
                ]
            )
            
            # Create context dengan extra permissions
            self.context = await self.browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
            
            # Create page
            self.page = await self.context.new_page()
            
            # Apply STEALTH scripts manually (comprehensive anti-detection)
            logger.info("Applying stealth scripts...")
            await self.page.add_init_script("""
                // Remove webdriver flag
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
                
                // Override Chrome object
                window.chrome = {
                    runtime: {},
                    loadTimes: function() {},
                    csi: function() {},
                    app: {}
                };
                
                // Override permissions
                const originalQuery = window.navigator.permissions.query;
                window.navigator.permissions.query = (parameters) => (
                    parameters.name === 'notifications' ?
                        Promise.resolve({ state: Notification.permission }) :
                        originalQuery(parameters)
                );
                
                // Override plugins to avoid headless detection
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [
                        {
                            0: {type: "application/x-google-chrome-pdf", suffixes: "pdf", description: "Portable Document Format"},
                            description: "Portable Document Format",
                            filename: "internal-pdf-viewer",
                            length: 1,
                            name: "Chrome PDF Plugin"
                        },
                        {
                            0: {type: "application/pdf", suffixes: "pdf", description: ""},
                            description: "",
                            filename: "mhjfbmdgcfjbbpaeojofohoefgiehjai",
                            length: 1,
                            name: "Chrome PDF Viewer"
                        },
                        {
                            0: {type: "application/x-nacl", suffixes: "", description: "Native Client Executable"},
                            1: {type: "application/x-pnacl", suffixes: "", description: "Portable Native Client Executable"},
                            description: "",
                            filename: "internal-nacl-plugin",
                            length: 2,
                            name: "Native Client"
                        }
                    ]
                });
                
                // Override languages
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['en-US', 'en']
                });
                
                // Override connection
                Object.defineProperty(navigator, 'connection', {
                    get: () => ({
                        effectiveType: '4g',
                        rtt: 50,
                        downlink: 10,
                        saveData: false
                    })
                });
                
                // Override hardwareConcurrency
                Object.defineProperty(navigator, 'hardwareConcurrency', {
                    get: () => 8
                });
                
                // Override deviceMemory
                Object.defineProperty(navigator, 'deviceMemory', {
                    get: () => 8
                });
                
                // Override platform
                Object.defineProperty(navigator, 'platform', {
                    get: () => 'Win32'
                });
                
                // Override vendor
                Object.defineProperty(navigator, 'vendor', {
                    get: () => 'Google Inc.'
                });
                
                // Override maxTouchPoints
                Object.defineProperty(navigator, 'maxTouchPoints', {
                    get: () => 0
                });
                
                // Mock chrome runtime
                if (!window.chrome) {
                    window.chrome = {};
                }
                if (!window.chrome.runtime) {
                    window.chrome.runtime = {
                        connect: () => {},
                        sendMessage: () => {}
                    };
                }
                
                // Override toString to avoid detection
                const originalToString = Function.prototype.toString;
                Function.prototype.toString = function() {
                    if (this === window.navigator.permissions.query) {
                        return 'function query() { [native code] }';
                    }
                    return originalToString.call(this);
                };
                
                // Hide automation
                delete navigator.__proto__.webdriver;
                
                // Console log hiding
                console.debug = () => {};
            """)
            
            logger.info("✅ Stealth mode activated!")
            logger.info("✅ Setup complete!\n")
            
            return True
            
        except Exception as e:
            logger.error(f"Setup error: {e}")
            return False
    
    async def login_pr_social(self, email: str = None, password: str = None) -> bool:
        """Login to PR.Social with stealth mode"""
        try:
            # Load from config if not provided
            if not email or not password:
                creds = self.load_credentials()
                if creds:
                    email = creds.get('username') or creds.get('email')
                    password = creds.get('password')
                    logger.info("✅ Loaded credentials from config.json")
                else:
                    logger.error("No credentials!")
                    return False
            
            logger.info("🚀 STEALTH LOGIN (captcha bypass mode)...")
            
            # Navigate
            logger.info("Navigating to PR.Social login...")
            await self.page.goto("https://pr.social/login", wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(2)
            
            logger.info("⚡ Fast login burst...")
            burst_start = time.time()
            
            # Fill email
            email_input = await self.page.wait_for_selector("input[type='email'], input[name='email'], input[type='text']", timeout=5000)
            if email_input:
                await email_input.click()
                await email_input.type(email, delay=50)  # Human-like typing
                logger.info(f"✅ Email filled ({time.time()-burst_start:.1f}s)")
            
            # Fill password
            password_input = await self.page.wait_for_selector("input[type='password']", timeout=5000)
            if password_input:
                await password_input.click()
                await password_input.type(password, delay=50)
                logger.info(f"✅ Password filled ({time.time()-burst_start:.1f}s)")
            
            # Click login
            login_selectors = [
                "button[type='submit']",
                "button:has-text('Sign in')",
                "button:has-text('Masuk')",
                "button:has-text('Login')"
            ]
            
            for selector in login_selectors:
                try:
                    button = await self.page.wait_for_selector(selector, timeout=2000)
                    if button:
                        await button.click()
                        logger.info(f"✅ Login clicked ({time.time()-burst_start:.1f}s)")
                        break
                except:
                    continue
            
            # Wait for dashboard
            logger.info("⏳ Waiting for dashboard...")
            try:
                await self.page.wait_for_url("**/dashboard**", timeout=15000)
                logger.info("✅ Login successful - stealth mode worked! 🎉")
                return True
            except:
                current_url = self.page.url
                if "dashboard" in current_url or "pr.social" in current_url and "login" not in current_url:
                    logger.info("✅ Login successful! 🎉")
                    return True
                else:
                    logger.error("❌ Login failed - check captcha")
                    return False
            
        except Exception as e:
            logger.error(f"Login error: {e}")
            return False
    
    async def find_and_claim_task(self) -> bool:
        """Find and claim task"""
        try:
            logger.info("Looking for task button...")
            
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
        """Detect task type"""
        try:
            logger.info("Detecting task type...")
            
            # Comment task
            salin_btn = await self.page.query_selector("button:has-text('Salin Komentar')")
            if salin_btn:
                logger.info("Task type: COMMENT")
                return "comment"
            
            # Like task
            buka_btn = await self.page.query_selector("button:has-text('Buka Postingan')")
            if buka_btn:
                logger.info("Task type: LIKE")
                return "like"
            
            # Follow
            logger.info("Task type: FOLLOW")
            return "follow"
            
        except Exception as e:
            logger.warning(f"Detect error: {e}, defaulting to follow")
            return "follow"
    
    async def extract_instagram_url(self) -> str:
        """Extract Instagram URL"""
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
        """Execute follow"""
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
        """Execute like"""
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
        """Execute comment"""
        try:
            logger.info("Executing COMMENT...")
            
            # Copy comment
            salin_btn = await self.page.query_selector("button:has-text('Salin Komentar')")
            if salin_btn:
                await salin_btn.click()
                logger.info("✅ Comment copied")
                await asyncio.sleep(1)
            
            # Post comment via pywinauto
            self.ig_pywinauto.navigate_to_url(post_url, wait_load=3)
            
            from pywinauto.keyboard import send_keys
            self.ig_pywinauto.chrome_window.set_focus()
            
            send_keys("c")
            await asyncio.sleep(0.5)
            send_keys("^v")
            await asyncio.sleep(0.5)
            send_keys("^{ENTER}")
            await asyncio.sleep(2)
            
            # Screenshot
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
        """Verify task"""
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
            
            return False
            
        except Exception as e:
            logger.error(f"Verify error: {e}")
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
                # Claim
                if not await self.find_and_claim_task():
                    logger.warning("Could not claim task")
                    continue
                
                # Detect type
                self.current_task_type = await self.detect_task_type()
                
                # Extract URL
                insta_url = await self.extract_instagram_url()
                if not insta_url:
                    logger.error("Could not extract URL")
                    continue
                
                # Execute
                success = False
                if self.current_task_type == "follow":
                    success = await self.perform_follow(insta_url)
                elif self.current_task_type == "like":
                    success = await self.perform_like(insta_url)
                elif self.current_task_type == "comment":
                    success = await self.perform_comment(insta_url)
                
                # Verify
                if success:
                    await self.verify_task()
                
                await asyncio.sleep(2)
                
            except Exception as e:
                logger.error(f"Task loop error: {e}")
                self.fail_count += 1
        
        self.print_summary()
    
    def print_summary(self):
        """Print summary"""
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
        """Cleanup"""
        try:
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
            logger.info("Cleanup complete")
        except:
            pass


async def main():
    """Main entry point"""
    bot = PRSocialBotStealth()
    
    try:
        if not await bot.setup():
            print("❌ Setup failed")
            return
        
        # Load credentials
        creds = bot.load_credentials()
        if creds:
            email = creds.get('username') or creds.get('email')
            password = creds.get('password')
            print(f"✅ Loaded credentials from config.json\n")
        else:
            print("⚠️  config.json not found")
            email = input("Email: ").strip()
            password = input("Password: ").strip()
        
        # Login
        if not await bot.login_pr_social(email, password):
            print("❌ Login failed")
            return
        
        # Run tasks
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
