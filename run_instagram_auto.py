"""
PR.Social Instagram Bot - Direct Auto-Execute (No Interactive Menu)
Langsung jalankan Instagram automation dengan pywinauto, bypass CDP detection
"""
import asyncio
import sys
from pr_social_task_bot import PRSocialTaskBot


async def main():
    """Direct auto-execution with setup instructions"""
    print("\n" + "=" * 70)
    print("  PR.SOCIAL INSTAGRAM BOT - Hybrid Mode")
    print("  Dashboard: Playwright | Instagram: pywinauto")
    print("=" * 70 + "\n")
    
    # Print setup instructions
    print("🔧 MODE: Hybrid (Playwright + pywinauto)")
    print("  • PR.Social dashboard → Playwright (claim/verify tasks)")
    print("  • Instagram actions → pywinauto (bypass detection)\n")
    
    print("📋 LANGKAH SETUP (WAJIB):\n")
    print("1. Buka Chrome dengan remote debugging port:")
    print("   chrome.exe --remote-debugging-port=9223\n")
    
    print("2. Di Chrome tersebut, buka 2 tab:")
    print("   Tab 1: Login Instagram (instagram.com)")
    print("   Tab 2: Login PR.Social dashboard (pr.social/dashboard)\n")
    
    print("3. Pastikan kedua akun sudah login dan aktif\n")
    
    print("=" * 70 + "\n")
    
    confirm = input("Sudah setup Chrome dengan port 9223? (y/n): ").strip().lower()
    
    if confirm != 'y':
        print("\n❌ Setup Chrome dulu!")
        print("\nContoh command:")
        print('  chrome.exe --remote-debugging-port=9223\n')
        sys.exit(0)
    
    try:
        # Create bot instance with hybrid mode
        bot = PRSocialTaskBot(
            platform='instagram',
            browser_mode='existing',  # Connect to Chrome port 9223
            browser_port=9223,
            automation_backend='pywinauto',  # Use pywinauto for Instagram
            use_pywinauto=True
        )
        
        print("\n[INFO] Starting bot...\n")
        print("[INFO] Configuration:")
        print("  • Platform: Instagram")
        print("  • Dashboard: Playwright (CDP port 9223)")
        print("  • Instagram backend: pywinauto (bypass detection)\n")
        
        # Run automation
        await bot.run()
        
    except KeyboardInterrupt:
        print("\n\n[WARN] Interrupted by user")
    except Exception as e:
        print(f"\n[ERR] Fatal error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\n[INFO] Cleanup completed\n")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[INFO] Goodbye!\n")
        sys.exit(0)
