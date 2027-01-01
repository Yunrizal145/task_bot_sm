"""
Instagram Automation dengan pywinauto - Standalone Runner
Bypass Instagram CDP detection menggunakan Windows UI Automation
"""
import sys
import time
import random
from modules.instagram_pywinauto import InstagramPywinauto


def print_banner():
    """Print banner"""
    print("\n" + "=" * 70)
    print("  INSTAGRAM AUTOMATION - pywinauto Mode")
    print("  Bypass CDP Detection with Windows UI Automation")
    print("=" * 70)
    print("\n⚠️  IMPORTANT:")
    print("  1. Chrome HARUS sudah running")
    print("  2. Chrome HARUS sudah login Instagram")
    print("  3. Window Chrome HARUS visible (tidak minimize)")
    print("=" * 70 + "\n")


def select_action():
    """Pilih action yang akan dijalankan"""
    print("╔════════════════════════════════════════════╗")
    print("║          SELECT ACTION TYPE                ║")
    print("╚════════════════════════════════════════════╝\n")
    
    actions = {
        '1': 'Follow User',
        '2': 'Like Post',
        '3': 'Comment on Post',
        '4': 'Send Direct Message',
        '5': 'Test Connection Only'
    }
    
    for key, name in actions.items():
        print(f"  {key}. {name}")
    
    print("  0. Exit\n")
    
    while True:
        choice = input("Enter action (0-5): ").strip()
        if choice == '0':
            print("\n[INFO] Exiting...\n")
            sys.exit(0)
        elif choice in actions:
            return choice
        else:
            print("❌ Invalid choice. Please enter 0-5.\n")


def get_user_input(action_type):
    """Get input dari user berdasarkan action type"""
    data = {}
    
    if action_type == '1':  # Follow
        data['username'] = input("Enter username to follow (without @): ").strip()
    
    elif action_type == '2':  # Like
        data['post_url'] = input("Enter post URL: ").strip()
    
    elif action_type == '3':  # Comment
        data['post_url'] = input("Enter post URL: ").strip()
        data['comment'] = input("Enter comment text: ").strip()
    
    elif action_type == '4':  # DM
        data['username'] = input("Enter username to send DM (without @): ").strip()
        data['message'] = input("Enter message: ").strip()
    
    return data


def execute_action(ig: InstagramPywinauto, action_type: str, data: dict):
    """Execute action berdasarkan pilihan"""
    
    if action_type == '1':  # Follow
        print(f"\n[*] Following @{data['username']}...")
        success = ig.follow_user(data['username'])
        
        if success:
            print(f"✅ Successfully followed @{data['username']}")
        else:
            print(f"❌ Failed to follow @{data['username']}")
        
        return success
    
    elif action_type == '2':  # Like
        print(f"\n[*] Liking post: {data['post_url']}")
        success = ig.like_post(data['post_url'])
        
        if success:
            print(f"✅ Post liked!")
        else:
            print(f"❌ Failed to like post")
        
        return success
    
    elif action_type == '3':  # Comment
        print(f"\n[*] Commenting on post: {data['post_url']}")
        success = ig.comment_on_post(data['post_url'], data['comment'])
        
        if success:
            print(f"✅ Comment posted: {data['comment']}")
        else:
            print(f"❌ Failed to post comment")
        
        return success
    
    elif action_type == '4':  # DM
        print(f"\n[*] Sending DM to @{data['username']}...")
        success = ig.send_dm(data['username'], data['message'])
        
        if success:
            print(f"✅ DM sent to @{data['username']}")
        else:
            print(f"❌ Failed to send DM")
        
        return success
    
    elif action_type == '5':  # Test only
        print("\n✅ Connection test successful!")
        return True
    
    return False


def ask_rate_limiting():
    """Tanya apakah mau pakai rate limiting"""
    print("\n╔════════════════════════════════════════════╗")
    print("║           RATE LIMITING                    ║")
    print("╚════════════════════════════════════════════╝\n")
    print("  Enable rate limiting to avoid Instagram ban?")
    print("  (Recommended: Yes)")
    print()
    print("  Follow:  30-60s delay between actions")
    print("  Like:    15-30s delay between actions")
    print("  Comment: 60-120s delay between actions")
    print("  DM:      180-300s delay between actions")
    print()
    
    choice = input("Enable rate limiting? (y/n) [y]: ").strip().lower()
    return choice != 'n'


def get_rate_limit_delay(action_type: str, use_rate_limiting: bool):
    """Get delay berdasarkan action type"""
    if not use_rate_limiting:
        return 0
    
    delays = {
        '1': (30, 60),    # Follow
        '2': (15, 30),    # Like
        '3': (60, 120),   # Comment
        '4': (180, 300),  # DM
        '5': (0, 0)       # Test only
    }
    
    min_delay, max_delay = delays.get(action_type, (30, 60))
    
    if min_delay == 0:
        return 0
    
    return random.uniform(min_delay, max_delay)


def ask_continue():
    """Tanya apakah mau lanjut action lagi"""
    print("\n" + "=" * 70)
    choice = input("Do another action? (y/n): ").strip().lower()
    return choice == 'y'


def main():
    """Main entry point"""
    print_banner()
    
    # Initialize Instagram pywinauto
    ig = InstagramPywinauto()
    
    # Test 1: Check Chrome running
    print("[1/3] Checking if Chrome is running...")
    if not ig.is_chrome_running():
        print("\n❌ Chrome is not running!")
        print("\nPlease:")
        print("  1. Open Chrome")
        print("  2. Login to Instagram")
        print("  3. Keep Chrome window open")
        print("  4. Run this script again\n")
        sys.exit(1)
    
    print("✅ Chrome is running")
    
    # Test 2: Connect to Chrome
    print("\n[2/3] Connecting to Chrome window...")
    if not ig.connect_to_chrome():
        print("\n❌ Failed to connect to Chrome!")
        print("\nTroubleshooting:")
        print("  - Make sure Chrome window is open (not minimized)")
        print("  - Close other browser windows (Edge, Firefox)")
        print("  - Try restarting Chrome\n")
        sys.exit(1)
    
    print("✅ Connected to Chrome")
    
    # Test 3: Check Instagram login
    print("\n[3/3] Checking Instagram login status...")
    if not ig.check_logged_in():
        print("\n⚠️  Could not verify Instagram login status")
        print("\nPlease make sure you are logged in to Instagram in Chrome.")
        
        choice = input("\nContinue anyway? (y/n): ").strip().lower()
        if choice != 'y':
            print("\n[INFO] Cancelled by user\n")
            sys.exit(0)
    else:
        print("✅ Instagram session detected")
    
    # Ask rate limiting preference
    use_rate_limiting = ask_rate_limiting()
    
    # Main loop
    action_count = 0
    
    try:
        while True:
            # Select action
            action_type = select_action()
            
            # Get input data
            if action_type != '5':  # Not test only
                data = get_user_input(action_type)
            else:
                data = {}
            
            # Confirm
            print("\n" + "=" * 70)
            print("Ready to execute. Press ENTER to continue...")
            input()
            
            # Execute
            success = execute_action(ig, action_type, data)
            action_count += 1
            
            # Rate limiting
            if success and action_type != '5':
                delay = get_rate_limit_delay(action_type, use_rate_limiting)
                
                if delay > 0:
                    print(f"\n⏳ Rate limiting: waiting {delay:.1f}s before next action...")
                    print("   (Press Ctrl+C to skip wait)")
                    
                    try:
                        time.sleep(delay)
                    except KeyboardInterrupt:
                        print("\n   Wait skipped by user")
            
            # Ask continue
            if not ask_continue():
                break
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user (Ctrl+C)")
    
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup
        print("\n" + "=" * 70)
        print(f"SESSION SUMMARY")
        print("=" * 70)
        print(f"  Total actions executed: {action_count}")
        print(f"  Rate limiting: {'Enabled' if use_rate_limiting else 'Disabled'}")
        print("=" * 70)
        
        ig.close()
        
        print("\n✅ Session closed. Chrome will remain open.\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[INFO] Goodbye!\n")
        sys.exit(0)
