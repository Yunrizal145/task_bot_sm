"""
PR.Social Task Bot - Main Entry Point
Interactive menu untuk PR.Social task-driven automation
"""
import asyncio
import sys
from pr_social_task_bot import PRSocialTaskBot

class PRSocialBotMenu:
    """Interactive menu untuk PR.Social bot"""
    
    def __init__(self):
        self.platforms = {
            '1': 'Instagram',
            '2': 'Twitter',
            '3': 'YouTube',
            '4': 'TikTok'
        }
        
    def print_banner(self):
        """Print welcome banner"""
        print("\n" + "=" * 70)
        print("  PR.SOCIAL TASK BOT - Automated Task Execution")
        print("  Task-Driven Automation (Follow/Like/Subscribe from Dashboard)")
        print("=" * 70 + "\n")
    
    def select_platform(self) -> str:
        """Select social media platform"""
        print("╔════════════════════════════════════════════╗")
        print("║     SELECT SOCIAL MEDIA PLATFORM           ║")
        print("╚════════════════════════════════════════════╝\n")
        
        for key, name in self.platforms.items():
            print(f"  {key}. {name}")
        
        print("  0. Exit\n")
        
        while True:
            choice = input("Enter platform (0-4): ").strip()
            if choice == '0':
                print("\n[INFO] Exiting...\n")
                sys.exit(0)
            elif choice in self.platforms:
                return self.platforms[choice].lower()
            else:
                print("❌ Invalid choice. Please enter 0-4.\n")
    
    def select_browser_mode(self) -> dict:
        """Select browser connection mode"""
        print("\n╔════════════════════════════════════════════╗")
        print("║          BROWSER CONNECTION MODE           ║")
        print("╚════════════════════════════════════════════╝\n")
        print("  1. Connect to Chrome - Port 9222 (default)")
        print("  2. Connect to Chrome - Port 9223 (testing account)")
        print("  3. Custom port (manual entry)")
        print("  4. Launch new Chromium (fresh session)\n")
        
        while True:
            choice = input("Enter mode (1-4): ").strip()
            
            if choice == '1':
                return {'mode': 'existing', 'port': 9222}
            elif choice == '2':
                return {'mode': 'existing', 'port': 9223}
            elif choice == '3':
                try:
                    port = int(input("Enter custom port: ").strip())
                    return {'mode': 'existing', 'port': port}
                except ValueError:
                    print("❌ Invalid port number\n")
            elif choice == '4':
                return {'mode': 'new', 'port': None}
            else:
                print("❌ Invalid choice. Please enter 1-4.\n")
    
    def confirm_start(self, platform: str, browser_config: dict) -> bool:
        """Confirm before starting"""
        print(f"\n{'=' * 70}")
        print(f"Configuration Summary:")
        print(f"  Platform: {platform.title()}")
        
        if browser_config['mode'] == 'existing':
            print(f"  Browser: Existing Chrome (Port {browser_config['port']})")
            print(f"  Note: Make sure Chrome is running with --remote-debugging-port={browser_config['port']}")
        else:
            print(f"  Browser: New Chromium (Fresh session)")
            print(f"  Note: You'll need to login to {platform.title()} manually")
        
        print(f"{'=' * 70}\n")
        
        confirm = input("Start automation? (y/n): ").strip().lower()
        return confirm == 'y'
    
    async def run(self):
        """Main menu flow"""
        self.print_banner()
        
        # Select platform
        platform = self.select_platform()
        
        # Select browser mode
        browser_config = self.select_browser_mode()
        
        # Confirm
        if not self.confirm_start(platform, browser_config):
            print("\n[INFO] Cancelled by user\n")
            return
        
        # Create bot instance
        bot = PRSocialTaskBot(
            platform=platform,
            browser_mode=browser_config['mode'],
            browser_port=browser_config.get('port')
        )
        
        # Run automation
        try:
            await bot.run()
        except KeyboardInterrupt:
            print("\n\n[WARN] Interrupted by user")
        except Exception as e:
            print(f"\n[ERR] Fatal error: {e}")
        finally:
            await bot.cleanup()


async def main():
    """Entry point"""
    menu = PRSocialBotMenu()
    await menu.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n[INFO] Goodbye!\n")
        sys.exit(0)
