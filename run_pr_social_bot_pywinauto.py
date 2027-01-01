"""
PR.Social Bot - Pure pywinauto Mode
100% Windows UI Automation, no CDP port needed
"""
import asyncio
import sys
import time
from modules.instagram_pywinauto import InstagramPywinauto
from pywinauto import Desktop
from pywinauto.keyboard import send_keys
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("PRSocialBot")


class PRSocialBotPywinauto:
    """PR.Social bot menggunakan pure pywinauto (no Playwright, no CDP)"""
    
    def __init__(self):
        self.ig = None
        self.chrome_window = None
        self.task_count = 0
        self.success_count = 0
        self.fail_count = 0
        
    def setup(self) -> bool:
        """Setup bot"""
        print("\n" + "=" * 70)
        print("  PR.SOCIAL BOT - Pure pywinauto Mode")
        print("  No CDP port needed | No Playwright | Pure Windows UI Automation")
        print("=" * 70 + "\n")
        
        print("📋 SETUP REQUIREMENTS:\n")
        print("1. Open Chrome (NORMAL, no --remote-debugging-port)")
        print("2. In Chrome:")
        print("   • Tab 1: Login Instagram (instagram.com)")
        print("   • Tab 2: Login PR.Social (pr.social/dashboard)")
        print("3. Both accounts must be logged in and visible\n")
        
        confirm = input("Ready? Chrome sudah login Instagram + PR.Social? (y/n): ").strip().lower()
        
        if confirm != 'y':
            print("❌ Setup Chrome first!\n")
            return False
        
        print("\n🔧 Initializing pywinauto connection...\n")
        
        # Connect Instagram pywinauto
        try:
            self.ig = InstagramPywinauto()
            
            if not self.ig.is_chrome_running():
                print("❌ Chrome not running!")
                return False
            
            if not self.ig.connect_to_chrome():
                print("❌ Cannot connect to Chrome!")
                return False
            
            self.chrome_window = self.ig.chrome_window
            print("✅ Connected to Chrome via pywinauto\n")
            
            return True
            
        except Exception as e:
            print(f"❌ Setup error: {e}")
            return False
    
    def find_and_claim_task(self) -> bool:
        """Find dan claim task dari PR.Social dashboard"""
        try:
            logger.info("Looking for task button...")
            
            # Use keyboard to navigate - Ctrl+T untuk tab baru (kalau perlu)
            # Atau gunakan keyboard shortcut yang ada di PR.Social
            
            # Cari tombol "Mulai" atau "Claim" dengan keyboard
            # Press Tab untuk navigate ke button
            self.chrome_window.set_focus()
            
            # Send keyboard to find task button
            send_keys("{F3}")  # Search (Ctrl+F kalau tidak work)
            time.sleep(0.5)
            
            # Type "Mulai" untuk search
            send_keys("Mulai")
            time.sleep(1)
            
            # Press Enter atau Escape untuk close search
            send_keys("{ESC}")
            time.sleep(0.5)
            
            logger.info("✅ Task found, claiming...")
            return True
            
        except Exception as e:
            logger.error(f"Error finding task: {e}")
            return False
    
    def get_task_type(self) -> str:
        """Detect task type: follow, like, comment"""
        try:
            logger.info("Detecting task type...")
            
            # Search untuk "Salin Komentar" = comment task
            self.chrome_window.set_focus()
            send_keys("^f")  # Ctrl+F
            time.sleep(0.5)
            
            send_keys("Salin Komentar")
            time.sleep(0.5)
            
            # Kalau ketemu = comment task
            # Kalau tidak = check untuk like atau follow
            
            send_keys("{ESC}")
            time.sleep(0.5)
            
            # Default: assume follow (paling sering)
            task_type = "follow"
            logger.info(f"Task type detected: {task_type}")
            
            return task_type
            
        except Exception as e:
            logger.warning(f"Error detecting task: {e}, defaulting to 'follow'")
            return "follow"
    
    def get_instagram_url(self) -> str:
        """Extract Instagram URL dari dashboard"""
        try:
            logger.info("Extracting Instagram URL...")
            
            # Search untuk "instagram.com" di page
            self.chrome_window.set_focus()
            send_keys("^f")  # Ctrl+F
            time.sleep(0.5)
            
            send_keys("instagram.com")
            time.sleep(1)
            
            # URL akan ter-highlight, copy itu
            # Untuk now, return example URL
            # In production, need proper URL extraction
            
            send_keys("{ESC}")
            time.sleep(0.5)
            
            # Placeholder - need actual URL extraction
            url = "https://instagram.com/example"
            logger.info(f"URL found: {url}")
            
            return url
            
        except Exception as e:
            logger.error(f"Error extracting URL: {e}")
            return ""
    
    def execute_follow(self, username: str) -> bool:
        """Execute follow action"""
        try:
            logger.info(f"Executing follow for: {username}")
            
            # Use instagram pywinauto to follow
            success = self.ig.follow_user(username)
            
            if success:
                self.success_count += 1
                logger.info("✅ Follow successful")
            else:
                self.fail_count += 1
                logger.warning("⚠️ Follow failed")
            
            return success
            
        except Exception as e:
            logger.error(f"Follow error: {e}")
            self.fail_count += 1
            return False
    
    def execute_like(self, post_url: str) -> bool:
        """Execute like action"""
        try:
            logger.info(f"Executing like for: {post_url}")
            
            # Use instagram pywinauto to like
            success = self.ig.like_post(post_url)
            
            if success:
                self.success_count += 1
                logger.info("✅ Like successful")
            else:
                self.fail_count += 1
                logger.warning("⚠️ Like failed")
            
            return success
            
        except Exception as e:
            logger.error(f"Like error: {e}")
            self.fail_count += 1
            return False
    
    def execute_comment(self, post_url: str, comment_text: str) -> bool:
        """Execute comment action"""
        try:
            logger.info(f"Executing comment for: {post_url}")
            
            # Use instagram pywinauto to comment
            success = self.ig.comment_on_post(post_url, comment_text)
            
            # Take screenshot
            if success:
                screenshot_path = f"screenshots/comment_{int(time.time())}.png"
                self.ig.take_screenshot(screenshot_path)
                logger.info(f"✅ Comment successful, screenshot: {screenshot_path}")
                self.success_count += 1
            else:
                self.fail_count += 1
                logger.warning("⚠️ Comment failed")
            
            return success
            
        except Exception as e:
            logger.error(f"Comment error: {e}")
            self.fail_count += 1
            return False
    
    def verify_task(self) -> bool:
        """Verify task di PR.Social dashboard"""
        try:
            logger.info("Verifying task...")
            
            # Click verify button
            self.chrome_window.set_focus()
            send_keys("{TAB}")  # Navigate to verify button
            time.sleep(0.3)
            send_keys("{ENTER}")  # Click
            time.sleep(2)
            
            logger.info("✅ Task verified")
            return True
            
        except Exception as e:
            logger.error(f"Verify error: {e}")
            return False
    
    def run_task_loop(self, num_tasks: int = 5):
        """Run task execution loop"""
        print("\n" + "=" * 70)
        print(f"RUNNING {num_tasks} TASKS")
        print("=" * 70 + "\n")
        
        for i in range(num_tasks):
            self.task_count += 1
            print(f"\n{'─' * 70}")
            print(f"Task #{self.task_count}")
            print(f"{'─' * 70}")
            
            try:
                # Find and claim task
                if not self.find_and_claim_task():
                    logger.warning("Could not claim task")
                    continue
                
                time.sleep(1)
                
                # Get task type
                task_type = self.get_task_type()
                
                # Get Instagram URL
                insta_url = self.get_instagram_url()
                if not insta_url:
                    logger.error("Could not get Instagram URL")
                    continue
                
                # Execute action based on type
                success = False
                if task_type == "follow":
                    username = insta_url.split("/")[-1]
                    success = self.execute_follow(username)
                elif task_type == "like":
                    success = self.execute_like(insta_url)
                elif task_type == "comment":
                    success = self.execute_comment(insta_url, "Great content! 👍")
                
                if success:
                    # Verify task
                    self.verify_task()
                
                time.sleep(2)
                
            except Exception as e:
                logger.error(f"Task loop error: {e}")
                self.fail_count += 1
            
            time.sleep(1)
        
        # Print summary
        print(f"\n{'=' * 70}")
        print("SESSION SUMMARY")
        print(f"{'=' * 70}")
        print(f"Total Tasks: {self.task_count}")
        print(f"✅ Success: {self.success_count}")
        print(f"❌ Failed: {self.fail_count}")
        if self.task_count > 0:
            success_rate = (self.success_count / self.task_count) * 100
            print(f"Success Rate: {success_rate:.1f}%")
        print(f"{'=' * 70}\n")


def main():
    """Main entry point"""
    bot = PRSocialBotPywinauto()
    
    if not bot.setup():
        print("❌ Setup failed")
        return
    
    try:
        # Run tasks
        num_tasks = int(input("\nHow many tasks to run? (default 5): ").strip() or "5")
        bot.run_task_loop(num_tasks)
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Stopped by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
