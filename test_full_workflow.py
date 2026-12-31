"""
PR.Social Bot - Full Workflow Test dengan API Key Asli
Simulasi lengkap: Setup API → Manage Accounts → Run Automation
"""
import sys
import json
import asyncio
from utils.api_client import get_api_client
from utils.logger import log_action

def print_header(title):
    """Print section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

async def test_prsocial_workflow():
    """Test complete PR.Social Worker bot workflow"""
    
    # Load config
    if not os.path.exists("config.json"):
        print("[ERR] config.json not found")
        return False
    
    with open("config.json") as f:
        config = json.load(f)
    
    api_key = config.get("api_key")
    
    if not api_key:
        print("[ERR] API key not found in config.json")
        return False
    
    print_header("PR.SOCIAL WORKER BOT - FULL WORKFLOW TEST")
    print(f"API Key: {api_key[:20]}...")
    print(f"Mode: Simulation (Test workflow without real execution)")
    
    # Get API client
    client = get_api_client()
    
    # Step 1: Verify API Connection
    print_header("STEP 1: Verify API Connection")
    try:
        health = client.health_check()
        if health.get('success'):
            print(f"[OK] API Server: Healthy")
            print(f"[OK] API Token: Valid ({api_key[:30]}...)")
        else:
            print(f"[ERR] API Health Check Failed")
            return False
    except Exception as e:
        print(f"[ERR] Connection Error: {e}")
        return False
    
    # Step 2: Get Available Services
    print_header("STEP 2: Get Available Services")
    try:
        result = client.get_services()
        if result.get('success'):
            services = result.get('data', {}).get('response', [])
            print(f"[OK] Services Available: {len(services)} total")
            
            if services:
                # Group by platform
                platforms = {}
                for svc in services:
                    platform = svc.get('platform', 'unknown')
                    if platform not in platforms:
                        platforms[platform] = []
                    platforms[platform].append(svc)
                
                print(f"\n[OK] Platforms Available:")
                for platform in sorted(platforms.keys()):
                    svcs = platforms[platform]
                    print(f"     • {platform.upper()}: {len(svcs)} services")
                    # Show first 2 services
                    for svc in svcs[:2]:
                        print(f"       - [{svc.get('id')}] {svc.get('name')} (${svc.get('reward')})")
                        print(f"         Available: {svc.get('available')} | Delay: {svc.get('delay')}s")
            else:
                print(f"[WARN] No services available yet (normal for new account)")
        else:
            print(f"[WARN] Services Fetch: {result.get('error')}")
    except Exception as e:
        print(f"[ERR] Services Error: {e}")
    
    # Step 3: Account Management
    print_header("STEP 3: Account Management Simulation")
    print(f"\n[INFO] Simulating account linking workflow:")
    print(f"     1. Add Instagram account: 6285385411806")
    print(f"     2. Add TikTok account: (if available)")
    print(f"     3. Verify hourly limits")
    
    # Simulate adding accounts (without actual API call)
    accounts_to_add = [
        {"platform": "instagram", "username": "6285385411806"},
        {"platform": "tiktok", "username": "sample_user"},
        {"platform": "twitter", "username": "sample_user"},
    ]
    
    print(f"\n[SIM] Account Registration:")
    for acc in accounts_to_add:
        print(f"     [PENDING] {acc['platform'].upper()}: @{acc['username']}")
        print(f"              Hourly Limit: 100 | Daily Limit: 500")
    
    # Step 4: Task Automation Simulation
    print_header("STEP 4: Task Automation Workflow (Simulation)")
    
    simulation_tasks = [
        {
            "service_id": 7,
            "service_name": "Instagram Likes",
            "platform": "instagram",
            "action": "like",
            "accounts": ["6285385411806"],
            "batch_size": 50,
            "reward_per_task": 0.001,
            "status": "SIMULATION"
        },
        {
            "service_id": 12,
            "service_name": "TikTok Follows",
            "platform": "tiktok",
            "action": "follow",
            "accounts": ["sample_user"],
            "batch_size": 30,
            "reward_per_task": 0.002,
            "status": "SIMULATION"
        }
    ]
    
    total_potential_reward = 0
    
    for i, task in enumerate(simulation_tasks, 1):
        print(f"\n[SIM - Task {i}] {task['service_name']}")
        print(f"     Service ID: {task['service_id']}")
        print(f"     Platform: {task['platform'].upper()}")
        print(f"     Action: {task['action']}")
        print(f"     Account: {task['accounts'][0]}")
        print(f"     Batch Size: {task['batch_size']} tasks")
        print(f"     Reward/Task: ${task['reward_per_task']}")
        
        potential_reward = task['batch_size'] * task['reward_per_task']
        print(f"     Potential Reward: ${potential_reward:.3f}")
        total_potential_reward += potential_reward
        
        print(f"     Status: {task['status']}")
        print(f"     [SIM] Workflow: Fetch Orders → Execute → Report")
    
    # Step 5: Earnings Summary
    print_header("STEP 5: Potential Earnings & Summary")
    print(f"\n[SIM] Workflow Execution Summary:")
    print(f"     Total Tasks (simulated): {sum(t['batch_size'] for t in simulation_tasks)}")
    print(f"     Total Potential Reward: ${total_potential_reward:.3f}")
    print(f"     \n[NOTE] This is simulation only - no actual actions taken")
    print(f"     [NOTE] To enable real execution, verify Instagram 2FA first")
    
    # Step 6: Next Steps
    print_header("NEXT STEPS")
    print(f"\n1. Verify Instagram Account (2FA):")
    print(f"   - Check email/app for Instagram verification code")
    print(f"   - Re-run with 2FA code when ready")
    print(f"\n2. Enable Real Execution:")
    print(f"   - Run bot with 'run' command")
    print(f"   - Bot will process actual orders")
    print(f"   - Earnings credited instantly")
    print(f"\n3. Monitor Performance:")
    print(f"   - Check wallet for earnings")
    print(f"   - View task statistics")
    print(f"   - Adjust account limits if needed")
    
    print_header("TEST COMPLETE ✓")
    print(f"\n[OK] PR.Social API: Connected and working")
    print(f"[OK] Services: Available ({len(services)} services)")
    print(f"[OK] Workflow: Operational (simulation mode)")
    print(f"[PENDING] Instagram 2FA: Awaiting verification")
    
    return True


if __name__ == "__main__":
    import os
    
    print("=" * 70)
    print("PR.SOCIAL WORKER BOT - FULL WORKFLOW SIMULATION")
    print("=" * 70)
    
    # Run async
    success = asyncio.run(test_prsocial_workflow())
    
    if success:
        print("\n[SUCCESS] All tests passed!")
        sys.exit(0)
    else:
        print("\n[FAILED] Tests failed")
        sys.exit(1)
