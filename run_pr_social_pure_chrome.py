"""
PR.Social Bot - Pure Chrome Mode
100% menggunakan existing Chrome + pywinauto untuk bypass detection
Tidak ada Playwright, tidak ada CDP, tidak ada automation flags
"""
import time
import logging
import json
import os
from modules.instagram_pywinauto import InstagramPywinauto
from pywinauto import Desktop
from pywinauto.keyboard import send_keys
import pyperclip

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("PRSocialPureChrome")


class PRSocialBotPureChrome:
    """PR.Social bot pure Chrome - no automation detection"""
    
    def __init__(self):
        self.ig = None
        self.chrome_window = None
        self.config_file = "config.json"
        
        self.task_count = 0
        self.success_count = 0
        self.fail_count = 0
        self.follow_count = 0
        self.like_count = 0
        self.comment_count = 0
    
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
    
    def setup(self) -> bool:
        """Setup bot"""
        print("\n" + "=" * 70)
        print("  PR.SOCIAL BOT - Pure Chrome Mode")
        print("  100% Chrome existing - NO automation detection")
        print("  No Playwright | No CDP | No navigator.webdriver")
        print("=" * 70 + "\n")
        
        print("📋 SETUP REQUIREMENTS:\n")
        print("1. Buka Chrome BIASA (no flags, no port):")
        print("   • Tab 1: Login PR.Social dashboard")
        print("   • Tab 2: Login Instagram")
        print("2. Kedua akun harus sudah login\n")
        
        confirm = input("Chrome sudah buka dengan PR.Social + Instagram login? (y/n): ").strip().lower()
        
        if confirm != 'y':
            print("❌ Setup Chrome first!\n")
            return False
        
        print("\n🔧 Connecting to Chrome...\n")
        
        try:
            # Connect Instagram pywinauto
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
    
    def login_pr_social_manual(self, email: str, password: str) -> bool:
        """Guide user untuk login PR.Social secara manual dengan copy-paste cepat"""
        try:
            print("\n" + "=" * 70)
            print("  MANUAL LOGIN GUIDE (Bypass Captcha)")
            print("=" * 70 + "\n")
            
            print("📋 Instructions:")
            print("1. Di Chrome, buka tab PR.Social login page")
            print("2. Bot akan copy email ke clipboard")
            print("3. Paste (Ctrl+V) ke field Email")
            print("4. Bot akan copy password ke clipboard")
            print("5. Paste (Ctrl+V) ke field Password")
            print("6. Click 'Sign in' CEPAT (dalam 3 detik)")
            print("7. Captcha akan GAGAL load karena terlalu cepat!\n")
            
            input("Press Enter ketika siap di halaman login PR.Social...")
            
            # Copy email to clipboard
            pyperclip.copy(email)
            print(f"\n✅ Email copied to clipboard: {email[:3]}***")
            print("   → Paste ke field Email (Ctrl+V)")
            input("   → Press Enter after pasted...")
            
            # Copy password to clipboard
            pyperclip.copy(password)
            print(f"✅ Password copied to clipboard: ***")
            print("   → Paste ke field Password (Ctrl+V)")
            print("   → Click 'Sign in' IMMEDIATELY!")
            input("   → Press Enter after logged in...")
            
            print("✅ Login complete!\n")
            return True
            
        except Exception as e:
            logger.error(f"Login error: {e}")
            return False
    
    def navigate_to_tasks(self) -> bool:
        """Navigate ke menu tugas"""
        try:
            print("\n📌 Navigate to Tasks Menu:")
            print("   1. Di Chrome PR.Social tab")
            print("   2. Click menu 'Tugas' atau 'Tasks'")
            print("   3. Wait for task list load\n")
            
            input("Press Enter ketika sudah di halaman Tasks...")
            print("✅ Ready at Tasks page\n")
            return True
            
        except Exception as e:
            logger.error(f"Navigate error: {e}")
            return False
    
    def find_task_button(self) -> bool:
        """Find tombol Mulai"""
        try:
            logger.info("Looking for 'Mulai' button...")
            
            # Focus Chrome
            self.chrome_window.set_focus()
            time.sleep(0.3)
            
            # Search untuk "Mulai"
            send_keys("^f")  # Ctrl+F
            time.sleep(0.5)
            
            send_keys("Mulai")
            time.sleep(0.5)
            
            # Escape search
            send_keys("{ESC}")
            time.sleep(0.5)
            
            logger.info("✅ Found 'Mulai' button area")
            print("\n⚠️  Manual step required:")
            print("   → Click tombol 'Mulai' untuk claim task")
            input("   → Press Enter after clicked...")
            
            return True
            
        except Exception as e:
            logger.error(f"Find task error: {e}")
            return False
    
    def detect_task_type(self) -> str:
        """Detect task type manually"""
        try:
            logger.info("Detecting task type...")
            
            print("\n❓ Task Type Detection:")
            print("   1 = Follow (2 columns: Buka Profil, Konfirmasi)")
            print("   2 = Like (2 columns: Buka Postingan, Konfirmasi)")
            print("   3 = Comment (3 columns: Salin Komentar, Buka Postingan, Screenshot)")
            
            task_input = input("\nPilih task type (1/2/3): ").strip()
            
            task_map = {
                "1": "follow",
                "2": "like",
                "3": "comment"
            }
            
            task_type = task_map.get(task_input, "follow")
            logger.info(f"Task type: {task_type.upper()}")
            
            return task_type
            
        except Exception as e:
            logger.warning(f"Detect task error: {e}")
            return "follow"
    
    def get_instagram_url(self) -> str:
        """Get Instagram URL from clipboard"""
        try:
            print("\n📋 Get Instagram URL:")
            print("   1. Highlight/select Instagram URL di dashboard")
            print("   2. Copy (Ctrl+C)")
            
            input("   → Press Enter after copied...")
            
            url = pyperclip.paste()
            logger.info(f"URL: {url}")
            
            return url
            
        except Exception as e:
            logger.error(f"Get URL error: {e}")
            return ""
    
    def execute_follow(self, username: str) -> bool:
        """Execute follow"""
        try:
            logger.info(f"Executing FOLLOW: {username}")
            success = self.ig.follow_user(username)
            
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
    
    def execute_like(self, post_url: str) -> bool:
        """Execute like"""
        try:
            logger.info(f"Executing LIKE: {post_url}")
            success = self.ig.like_post(post_url)
            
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
    
    def execute_comment(self, post_url: str) -> bool:
        """Execute comment"""
        try:
            logger.info("Executing COMMENT...")
            
            # Step 1: Copy comment from dashboard
            print("\n📋 Comment Task:")
            print("   1. Click 'Salin Komentar' button")
            print("   2. Comment text akan tercopy ke clipboard")
            input("   → Press Enter after copied...")
            
            comment_text = pyperclip.paste()
            logger.info(f"Comment text: {comment_text[:50]}...")
            
            # Step 2: Navigate to post
            logger.info(f"Navigating to post: {post_url}")
            self.ig.navigate_to_url(post_url, wait_load=3)
            
            # Step 3: Comment via keyboard
            self.chrome_window.set_focus()
            time.sleep(0.5)
            
            send_keys("c")  # Open comment
            time.sleep(0.5)
            send_keys("^v")  # Paste
            time.sleep(0.5)
            send_keys("^{ENTER}")  # Submit
            time.sleep(2)
            
            # Step 4: Screenshot
            screenshot_path = f"screenshots/comment_{int(time.time())}.png"
            self.ig.take_screenshot(screenshot_path)
            
            self.success_count += 1
            self.comment_count += 1
            logger.info("✅ Comment successful")
            
            return True
            
        except Exception as e:
            logger.error(f"Comment error: {e}")
            self.fail_count += 1
            return False
    
    def verify_task(self) -> bool:
        """Verify task"""
        try:
            print("\n✅ Task Verification:")
            print("   → Click tombol 'Check' atau 'Verify' di dashboard")
            input("   → Press Enter after verified...")
            
            logger.info("✅ Task verified")
            return True
            
        except Exception as e:
            logger.error(f"Verify error: {e}")
            return False
    
    def run_task_loop(self, num_tasks: int = 10):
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
                if not self.find_task_button():
                    logger.warning("Could not find task")
                    continue
                
                time.sleep(1)
                
                # Detect task type
                task_type = self.detect_task_type()
                
                # Get Instagram URL
                insta_url = self.get_instagram_url()
                if not insta_url:
                    logger.error("No Instagram URL")
                    continue
                
                # Execute action
                success = False
                if task_type == "follow":
                    username = insta_url.rstrip('/').split('/')[-1]
                    success = self.execute_follow(username)
                elif task_type == "like":
                    success = self.execute_like(insta_url)
                elif task_type == "comment":
                    success = self.execute_comment(insta_url)
                
                # Verify
                if success:
                    self.verify_task()
                
                time.sleep(2)
                
            except Exception as e:
                logger.error(f"Task loop error: {e}")
                self.fail_count += 1
        
        # Summary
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


def main():
    """Main entry point"""
    bot = PRSocialBotPureChrome()
    
    try:
        if not bot.setup():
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
        
        # Manual login guide
        if not bot.login_pr_social_manual(email, password):
            print("❌ Login cancelled")
            return
        
        # Navigate to tasks
        if not bot.navigate_to_tasks():
            print("❌ Navigation failed")
            return
        
        # Run tasks
        num_tasks = int(input("How many tasks? (default 10): ").strip() or "10")
        bot.run_task_loop(num_tasks)
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Stopped by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
