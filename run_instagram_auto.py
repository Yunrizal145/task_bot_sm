"""
PR.Social Instagram Bot - Direct Auto-Execute (No Interactive Menu)
Langsung jalankan Instagram automation dengan pywinauto, bypass CDP detection
"""
import asyncio
import sys
from pr_social_task_bot import PRSocialTaskBot


async def main():
    """Direct auto-execution without interactive menu"""
    print("\n" + "=" * 70)
    print("  PR.SOCIAL INSTAGRAM BOT - Auto Execute Mode")
    print("  Direct execution with pywinauto (bypass CDP detection)")
    print("=" * 70 + "\n")
    
    try:
        # Create bot instance with Instagram + pywinauto
        bot = PRSocialTaskBot(
            platform='instagram',
            browser_mode='existing',  # Use existing Chrome session
            automation_backend='pywinauto',  # Force pywinauto backend
            use_pywinauto=True
        )
        
        print("[INFO] Starting Instagram task automation...\n")
        print("[INFO] Configuration:")
        print("  • Platform: Instagram")
        print("  • Backend: pywinauto (bypass CDP detection)")
        print("  • Browser: Existing Chrome session (trusted device)")
        print("  • OTP: Not required (using existing session)\n")
        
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
