"""
Task Bot SM - Main Entry Point
Interactive menu untuk memilih platform dan menjalankan automation
Sequential execution (1 platform at a time)
"""
import os
import sys
import asyncio
from datetime import datetime

# Import all platform modules
from platforms.tiktok_automation import TikTokAutomation
from platforms.twitter_automation import TwitterAutomation
from platforms.youtube_automation import YouTubeAutomation
from platforms.instagram_automation import InstagramAutomation
from platforms.telegram_automation import TelegramAutomation

class BotMenu:
    """Interactive menu system untuk automation"""
    
    def __init__(self):
        self.platforms = {
            '1': ('TikTok', TikTokAutomation),
            '2': ('Twitter', TwitterAutomation),
            '3': ('YouTube', YouTubeAutomation),
            '4': ('Instagram', InstagramAutomation),
            '5': ('Telegram', TelegramAutomation),
        }
        self.logs_dir = "logs"
        self._ensure_logs_dir()
    
    def _ensure_logs_dir(self):
        """Ensure logs directory exists"""
        if not os.path.exists(self.logs_dir):
            os.makedirs(self.logs_dir)
    
    def print_banner(self):
        """Print welcome banner"""
        print("\n" + "=" * 70)
        print("  TASK BOT SM - Multi-Platform Automation")
        print("  Sequential Execution (1 Platform at a Time)")
        print("=" * 70)
        print(f"  Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 70 + "\n")
    
    def print_menu(self):
        """Print platform selection menu"""
        print("╔════════════════════════════════════════════╗")
        print("║          SELECT PLATFORM                   ║")
        print("╚════════════════════════════════════════════╝\n")
        
        for key, (name, _) in self.platforms.items():
            status = "✅" if name != "Instagram" else "⏳"
            print(f"  {key}. {status} {name}")
        
        print(f"  6. 🚀 Run All (Sequential)")
        print(f"  0. ❌ Exit\n")
    
    def get_user_choice(self):
        """Get user choice from menu"""
        while True:
            try:
                choice = input("Enter your choice (0-6): ").strip()
                if choice in list(self.platforms.keys()) + ['6', '0']:
                    return choice
                else:
                    print("❌ Invalid choice. Please enter 0-6.\n")
            except KeyboardInterrupt:
                print("\n\n[WARN] User interrupted")
                sys.exit(0)
            except Exception as e:
                print(f"❌ Error: {e}\n")
    
    async def run_platform(self, platform_key: str) -> bool:
        """Run automation untuk 1 platform"""
        
        if platform_key == '0':
            print("[INFO] Exiting...")
            return False
        
        if platform_key == '6':
            # Run all sequential
            await self.run_all_sequential()
            return True
        
        platform_name, platform_class = self.platforms[platform_key]
        
        print(f"\n{'=' * 70}")
        print(f"  Running: {platform_name} Automation")
        print(f"{'=' * 70}\n")
        
        start_time = datetime.now()
        
        try:
            # Create automation instance
            automation = platform_class()
            
            # Run automation
            success = await automation.run()
            
            # Calculate duration
            duration = datetime.now() - start_time
            
            # Print result summary
            self._print_result_summary(platform_name, success, duration)
            
            return True
            
        except Exception as e:
            print(f"\n❌ ERROR in {platform_name} automation:")
            print(f"   {str(e)}\n")
            
            duration = datetime.now() - start_time
            self._print_result_summary(platform_name, False, duration, error=str(e))
            
            return False
    
    async def run_all_sequential(self):
        """Run all platforms sequentially"""
        print(f"\n{'=' * 70}")
        print("  Running ALL Platforms (Sequential)")
        print(f"{'=' * 70}\n")
        
        results = {}
        
        for key in sorted(self.platforms.keys()):
            platform_name, _ = self.platforms[key]
            
            print(f"\n[{platform_name}] Starting...\n")
            
            success = await self.run_platform(key)
            results[platform_name] = success
            
            # Ask if continue
            if key != '5':  # Don't ask after last platform
                cont = input("\nContinue to next platform? (y/n): ").strip().lower()
                if cont != 'y':
                    print("[INFO] Stopped by user")
                    break
        
        # Print summary
        self._print_all_summary(results)
    
    def _print_result_summary(self, platform: str, success: bool, duration, error: str = None):
        """Print result summary untuk 1 platform"""
        status = "✅ SUCCESS" if success else "❌ FAILED"
        
        print(f"\n{'─' * 70}")
        print(f"Result Summary:")
        print(f"  Platform: {platform}")
        print(f"  Status: {status}")
        print(f"  Duration: {duration.total_seconds():.1f}s")
        
        if error:
            print(f"  Error: {error}")
        
        print(f"{'─' * 70}\n")
    
    def _print_all_summary(self, results: dict):
        """Print summary untuk semua platform"""
        print(f"\n{'=' * 70}")
        print("  ALL PLATFORMS SUMMARY")
        print(f"{'=' * 70}\n")
        
        for platform, success in results.items():
            status = "✅" if success else "❌"
            print(f"  {status} {platform}")
        
        total = len(results)
        success_count = sum(1 for v in results.values() if v)
        
        print(f"\n  Total: {success_count}/{total} successful")
        print(f"{'=' * 70}\n")
    
    async def run_interactive(self):
        """Run interactive menu loop"""
        self.print_banner()
        
        while True:
            self.print_menu()
            choice = self.get_user_choice()
            
            if choice == '0':
                print("\n[INFO] Thank you for using Task Bot SM!")
                print("[INFO] Goodbye!\n")
                break
            
            await self.run_platform(choice)
            
            # Ask if continue
            cont = input("\nContinue? (y/n): ").strip().lower()
            if cont != 'y':
                print("\n[INFO] Exiting...\n")
                break


async def main():
    """Main entry point"""
    menu = BotMenu()
    await menu.run_interactive()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n[WARN] Interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERR] Fatal error: {e}")
        sys.exit(1)
