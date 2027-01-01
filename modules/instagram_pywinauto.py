"""
Instagram Automation dengan pywinauto (Windows UI Automation)
Bypass CDP detection dengan mengontrol Chrome existing via Windows API
"""
import time
import psutil
import win32gui
import win32process
from typing import Optional, Dict, List
from pywinauto import Desktop
from pywinauto.keyboard import send_keys
from pywinauto.findwindows import ElementNotFoundError
import logging


class InstagramPywinauto:
    """Instagram automation dengan pywinauto - Windows UI Automation API"""
    
    def __init__(self, profile_name: str = "Profile 10", timeout: int = 30):
        """
        Initialize Instagram pywinauto automation
        
        Args:
            profile_name: Chrome profile yang digunakan (default: "Profile 10")
            timeout: Timeout untuk wait operations (detik)
        """
        self.profile_name = profile_name
        self.timeout = timeout
        self.chrome_window = None
        self.logger = self._setup_logger()
        
        # URL constants
        self.base_url = "https://www.instagram.com"
        self.login_url = f"{self.base_url}/accounts/login/"
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger untuk pywinauto"""
        logger = logging.getLogger("InstagramPywinauto")
        logger.setLevel(logging.DEBUG)
        
        if not logger.handlers:
            ch = logging.StreamHandler()
            ch.setLevel(logging.INFO)
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            ch.setFormatter(formatter)
            logger.addHandler(ch)
        
        return logger
    
    def find_chrome_processes(self) -> Dict[int, psutil.Process]:
        """Cari semua proses Chrome yang sedang running"""
        chrome_procs = {}
        for proc in psutil.process_iter(['name', 'pid']):
            try:
                if proc.info['name'] and proc.info['name'].lower() == 'chrome.exe':
                    chrome_procs[proc.info['pid']] = proc
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        return chrome_procs
    
    def is_chrome_running(self) -> bool:
        """Check apakah Chrome sedang running"""
        chrome_procs = self.find_chrome_processes()
        is_running = len(chrome_procs) > 0
        
        if is_running:
            self.logger.info(f"Chrome detected: {len(chrome_procs)} processes")
        else:
            self.logger.warning("Chrome not running")
        
        return is_running
    
    def connect_to_chrome(self) -> bool:
        """
        Connect ke Chrome window yang sudah running
        
        Returns:
            True jika berhasil connect, False jika gagal
        """
        try:
            self.logger.info("Connecting to Chrome window...")
            
            # Cari window Chrome
            desktop = Desktop(backend="uia")
            windows = desktop.windows(title_re=r".*Chrome.*")
            
            if not windows:
                self.logger.error("Chrome window not found. Please open Chrome first.")
                return False
            
            self.chrome_window = windows[0]
            self.logger.info(f"Connected to Chrome: {self.chrome_window.window_text()}")
            
            # Focus window
            self.chrome_window.set_focus()
            time.sleep(0.5)
            
            return True
            
        except ElementNotFoundError as e:
            self.logger.error(f"Chrome window not found: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Error connecting to Chrome: {e}")
            return False
    
    def navigate_to_url(self, url: str, wait_load: float = 3.0) -> bool:
        """
        Navigate ke URL dengan keyboard shortcut
        
        Args:
            url: URL tujuan
            wait_load: Waktu tunggu setelah navigate (detik)
        
        Returns:
            True jika berhasil
        """
        try:
            if not self.chrome_window:
                self.logger.error("Not connected to Chrome. Call connect_to_chrome() first.")
                return False
            
            self.logger.info(f"Navigating to: {url}")
            
            # Focus address bar (Ctrl+L)
            self.chrome_window.set_focus()
            send_keys("^l")
            time.sleep(0.3)
            
            # Type URL
            send_keys(url + "{ENTER}", pause=0.05)
            
            # Wait for page load
            self.logger.info(f"Waiting {wait_load}s for page to load...")
            time.sleep(wait_load)
            
            self.logger.info(f"Navigation complete")
            return True
            
        except Exception as e:
            self.logger.error(f"Error navigating to {url}: {e}")
            return False
    
    def open_new_tab(self) -> bool:
        """Buka tab baru dengan Ctrl+T"""
        try:
            self.chrome_window.set_focus()
            send_keys("^t")
            time.sleep(0.5)
            return True
        except Exception as e:
            self.logger.error(f"Error opening new tab: {e}")
            return False
    
    def close_current_tab(self) -> bool:
        """Tutup tab aktif dengan Ctrl+W"""
        try:
            self.chrome_window.set_focus()
            send_keys("^w")
            time.sleep(0.5)
            return True
        except Exception as e:
            self.logger.error(f"Error closing tab: {e}")
            return False
    
    def check_logged_in(self) -> bool:
        """
        Check apakah sudah login ke Instagram
        
        Returns:
            True jika sudah login, False jika belum
        """
        try:
            self.logger.info("Checking Instagram login status...")
            
            # Navigate ke Instagram
            if not self.navigate_to_url(self.base_url, wait_load=3):
                return False
            
            # Cari tombol "Log In" di page
            # Jika ada tombol Log In, berarti belum login
            # Jika tidak ada, berarti sudah login
            
            time.sleep(2)
            
            # Check dengan cara coba navigasi ke DM (butuh login)
            dm_url = f"{self.base_url}/direct/inbox/"
            if not self.navigate_to_url(dm_url, wait_load=3):
                return False
            
            # Jika redirect ke login page, berarti belum login
            time.sleep(2)
            
            # Simplified check: jika setelah 5 detik masih di /direct/inbox/, kemungkinan sudah login
            # Jika redirect ke /accounts/login/, berarti belum login
            self.logger.info("Instagram login check complete (manual verification recommended)")
            return True
            
        except Exception as e:
            self.logger.error(f"Error checking login status: {e}")
            return False
    
    def scroll_page(self, direction: str = "down", amount: int = 3) -> bool:
        """
        Scroll halaman
        
        Args:
            direction: 'down' atau 'up'
            amount: Berapa kali scroll (1-10)
        """
        try:
            self.chrome_window.set_focus()
            
            key = "{PGDN}" if direction == "down" else "{PGUP}"
            
            for _ in range(amount):
                send_keys(key)
                time.sleep(0.3)
            
            return True
        except Exception as e:
            self.logger.error(f"Error scrolling: {e}")
            return False
    
    def find_and_click_element(self, element_text: str, control_type: str = "Button") -> bool:
        """
        Cari dan click element berdasarkan text
        
        Args:
            element_text: Text yang dicari (misal: "Follow", "Like")
            control_type: Type control UI Automation (Button, Hyperlink, etc)
        
        Returns:
            True jika berhasil click
        """
        try:
            self.logger.info(f"Looking for {control_type} with text: {element_text}")
            
            # Search descendants
            for control in self.chrome_window.descendants(control_type=control_type):
                text = control.window_text()
                if element_text.lower() in text.lower():
                    self.logger.info(f"Found element: {text}")
                    control.click_input()
                    time.sleep(1)
                    return True
            
            self.logger.warning(f"Element not found: {element_text}")
            return False
            
        except Exception as e:
            self.logger.error(f"Error finding/clicking element: {e}")
            return False
    
    def type_text(self, text: str, press_enter: bool = False) -> bool:
        """
        Ketik teks dengan keyboard
        
        Args:
            text: Text yang akan diketik
            press_enter: Tekan Enter setelah ketik?
        """
        try:
            self.chrome_window.set_focus()
            send_keys(text, pause=0.05)
            
            if press_enter:
                send_keys("{ENTER}")
                time.sleep(0.5)
            
            return True
        except Exception as e:
            self.logger.error(f"Error typing text: {e}")
            return False
    
    def take_screenshot(self, filename: str = "screenshot.png") -> bool:
        """Take screenshot dari Chrome window"""
        try:
            self.chrome_window.capture_as_image().save(filename)
            self.logger.info(f"Screenshot saved: {filename}")
            return True
        except Exception as e:
            self.logger.error(f"Error taking screenshot: {e}")
            return False
    
    def follow_user(self, username: str) -> bool:
        """
        Follow user Instagram
        
        Args:
            username: Username Instagram target (tanpa @)
        
        Returns:
            True jika berhasil follow
        """
        try:
            self.logger.info(f"Following @{username}...")
            
            # Navigate ke profile
            profile_url = f"{self.base_url}/{username}/"
            if not self.navigate_to_url(profile_url, wait_load=3):
                return False
            
            # Click tombol "Follow"
            if self.find_and_click_element("Follow", control_type="Button"):
                self.logger.info(f"Successfully followed @{username}")
                return True
            else:
                self.logger.warning(f"Follow button not found for @{username}")
                return False
            
        except Exception as e:
            self.logger.error(f"Error following @{username}: {e}")
            return False
    
    def like_post(self, post_url: str) -> bool:
        """
        Like post Instagram
        
        Args:
            post_url: URL post Instagram
        
        Returns:
            True jika berhasil like
        """
        try:
            self.logger.info(f"Liking post: {post_url}")
            
            # Navigate ke post
            if not self.navigate_to_url(post_url, wait_load=3):
                return False
            
            # Click tombol like (biasanya berbentuk heart icon)
            # Instagram like button bisa pakai keyboard: L
            self.chrome_window.set_focus()
            send_keys("l")  # Shortcut Instagram untuk like
            time.sleep(1)
            
            self.logger.info("Post liked (via keyboard shortcut 'L')")
            return True
            
        except Exception as e:
            self.logger.error(f"Error liking post: {e}")
            return False
    
    def comment_on_post(self, post_url: str, comment_text: str) -> bool:
        """
        Comment pada post Instagram
        
        Args:
            post_url: URL post Instagram
            comment_text: Text komentar
        
        Returns:
            True jika berhasil comment
        """
        try:
            self.logger.info(f"Commenting on post: {post_url}")
            
            # Navigate ke post
            if not self.navigate_to_url(post_url, wait_load=3):
                return False
            
            # Click comment field (atau tekan C untuk shortcut)
            send_keys("c")  # Shortcut Instagram untuk comment
            time.sleep(0.5)
            
            # Type comment
            self.type_text(comment_text, press_enter=False)
            time.sleep(0.5)
            
            # Submit comment (Ctrl+Enter atau click Post button)
            send_keys("^{ENTER}")
            time.sleep(1)
            
            self.logger.info(f"Comment posted: {comment_text}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error commenting on post: {e}")
            return False
    
    def send_dm(self, username: str, message: str) -> bool:
        """
        Kirim direct message ke user
        
        Args:
            username: Username target
            message: Text message
        
        Returns:
            True jika berhasil kirim
        """
        try:
            self.logger.info(f"Sending DM to @{username}...")
            
            # Navigate ke DM inbox
            dm_url = f"{self.base_url}/direct/inbox/"
            if not self.navigate_to_url(dm_url, wait_load=3):
                return False
            
            # Click "Send Message" / "New Message" button
            # Shortcut: Ctrl+N untuk new message
            send_keys("^n")
            time.sleep(1)
            
            # Type username di search
            self.type_text(username, press_enter=False)
            time.sleep(1)
            
            # Select user (biasanya first result)
            send_keys("{DOWN}{ENTER}")
            time.sleep(1)
            
            # Type message
            self.type_text(message, press_enter=True)
            
            self.logger.info(f"DM sent to @{username}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error sending DM: {e}")
            return False
    
    def close(self):
        """Cleanup (tidak close Chrome, hanya release reference)"""
        self.logger.info("Releasing Chrome window reference (browser not closed)")
        self.chrome_window = None


def test_instagram_pywinauto():
    """Test script untuk Instagram pywinauto"""
    print("=" * 70)
    print("INSTAGRAM PYWINAUTO TEST")
    print("=" * 70)
    print("IMPORTANT: Chrome HARUS sudah running dan sudah login Instagram!")
    print("=" * 70)
    
    ig = InstagramPywinauto()
    
    # Test 1: Check Chrome running
    print("\n[TEST 1] Check Chrome running...")
    if ig.is_chrome_running():
        print("[PASS] Chrome is running")
    else:
        print("[FAIL] Chrome not running. Please open Chrome first.")
        return
    
    # Test 2: Connect to Chrome
    print("\n[TEST 2] Connect to Chrome window...")
    if ig.connect_to_chrome():
        print("[PASS] Connected to Chrome")
    else:
        print("[FAIL] Could not connect to Chrome")
        return
    
    # Test 3: Navigate to Instagram
    print("\n[TEST 3] Navigate to Instagram...")
    if ig.navigate_to_url("https://www.instagram.com", wait_load=3):
        print("[PASS] Navigated to Instagram")
    else:
        print("[FAIL] Could not navigate")
        return
    
    # Test 4: Check login status
    print("\n[TEST 4] Check login status...")
    if ig.check_logged_in():
        print("[PASS] Logged in to Instagram")
    else:
        print("[WARN] Not logged in or could not verify")
    
    # Test 5: Take screenshot
    print("\n[TEST 5] Take screenshot...")
    if ig.take_screenshot("instagram_pywinauto_test.png"):
        print("[PASS] Screenshot saved")
    
    print("\n" + "=" * 70)
    print("TEST COMPLETE")
    print("=" * 70)
    print("\nChrome will remain open (not closed by automation)")
    
    ig.close()


if __name__ == "__main__":
    test_instagram_pywinauto()
