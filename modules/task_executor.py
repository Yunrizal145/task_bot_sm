"""
Task Executor - Execute PR.Social orders automatically
Handles Instagram, TikTok, Twitter, YouTube, Telegram tasks
"""
import time
import random
from typing import Dict, List, Optional
from utils.logger import log_action


class TaskExecutor:
    """
    Executor untuk menjalankan tasks dari PR.Social Worker API
    
    Workflow:
    1. Get orders dari API (get_orders atau get_order)
    2. Execute action berdasarkan platform dan action type
    3. Report completion ke API (report_completions)
    """
    
    def __init__(self, api_client):
        self.api_client = api_client
        self.accounts = {}  # Platform -> list of account usernames
    
    def add_account(self, platform: str, username: str):
        """Register account untuk platform tertentu"""
        if platform not in self.accounts:
            self.accounts[platform] = []
        
        if username not in self.accounts[platform]:
            self.accounts[platform].append(username)
            log_action("Task Executor", "info", f"Added account {username} for {platform}")
    
    def get_registered_accounts(self, platform: str) -> List[str]:
        """Get list registered accounts untuk platform"""
        return self.accounts.get(platform, [])
    
    def execute_instagram_task(self, order: Dict) -> Dict:
        """
        Execute Instagram task
        
        Order format:
        {
            "id": 217931,
            "account": "user_one",
            "action": "like",
            "target": "https://instagram.com/p/ABC123/",
            "reward": 0.001
        }
        
        Actions: like, follow, comment, view, save
        """
        order_id = order.get('id')
        action = order.get('action')
        target = order.get('target')
        account = order.get('account')
        
        log_action("Instagram Task", "info", f"Executing {action} for order {order_id}")
        
        try:
            if action == 'like':
                return self._instagram_like(account, target, order_id)
            elif action == 'follow':
                return self._instagram_follow(account, target, order_id)
            elif action == 'comment':
                return self._instagram_comment(account, target, order.get('comment_text', ''), order_id)
            elif action == 'view':
                return self._instagram_view(account, target, order_id)
            elif action == 'save':
                return self._instagram_save(account, target, order_id)
            else:
                log_action("Instagram Task", "error", f"Unknown action: {action}")
                return {"success": False, "error": f"Unknown action: {action}"}
        
        except Exception as e:
            log_action("Instagram Task", "error", f"Order {order_id} failed: {e}")
            return {"success": False, "error": str(e)}
    
    def _instagram_like(self, account: str, target_url: str, order_id: int) -> Dict:
        """
        Like Instagram post
        
        TODO: Implement actual Instagram automation
        Options:
        1. Instagram Private API (instagrapi library)
        2. Browser automation (Playwright/Selenium)
        3. Instagram Graph API (business accounts only)
        
        For now: SIMULATION MODE
        """
        # Simulate processing time
        time.sleep(random.uniform(2, 5))
        
        # TODO: Actual implementation
        # from instagrapi import Client
        # cl = Client()
        # cl.login(username, password)
        # media_id = cl.media_pk_from_url(target_url)
        # cl.media_like(media_id)
        
        log_action("Instagram Like", "success", f"[SIMULATED] Liked {target_url}")
        return {
            "success": True,
            "order_id": order_id,
            "account": account,
            "action": "like",
            "simulated": True
        }
    
    def _instagram_follow(self, account: str, target_url: str, order_id: int) -> Dict:
        """Follow Instagram user"""
        time.sleep(random.uniform(2, 5))
        
        # TODO: Actual implementation
        # Extract username from URL
        # cl.user_follow(user_id)
        
        log_action("Instagram Follow", "success", f"[SIMULATED] Followed user from {target_url}")
        return {
            "success": True,
            "order_id": order_id,
            "account": account,
            "action": "follow",
            "simulated": True
        }
    
    def _instagram_comment(self, account: str, target_url: str, comment_text: str, order_id: int) -> Dict:
        """Comment on Instagram post"""
        time.sleep(random.uniform(3, 6))
        
        # TODO: Actual implementation
        # cl.media_comment(media_id, comment_text)
        
        log_action("Instagram Comment", "success", f"[SIMULATED] Commented on {target_url}")
        return {
            "success": True,
            "order_id": order_id,
            "account": account,
            "action": "comment",
            "simulated": True
        }
    
    def _instagram_view(self, account: str, target_url: str, order_id: int) -> Dict:
        """View Instagram story/reel"""
        time.sleep(random.uniform(5, 10))
        
        # TODO: Actual implementation
        # For stories: cl.story_seen([story_id])
        # For reels: Just view the media
        
        log_action("Instagram View", "success", f"[SIMULATED] Viewed {target_url}")
        return {
            "success": True,
            "order_id": order_id,
            "account": account,
            "action": "view",
            "simulated": True
        }
    
    def _instagram_save(self, account: str, target_url: str, order_id: int) -> Dict:
        """Save Instagram post"""
        time.sleep(random.uniform(2, 4))
        
        # TODO: Actual implementation
        # cl.media_save(media_id)
        
        log_action("Instagram Save", "success", f"[SIMULATED] Saved {target_url}")
        return {
            "success": True,
            "order_id": order_id,
            "account": account,
            "action": "save",
            "simulated": True
        }
    
    def execute_tiktok_task(self, order: Dict) -> Dict:
        """Execute TikTok task"""
        order_id = order.get('id')
        action = order.get('action')
        target = order.get('target')
        account = order.get('account')
        
        log_action("TikTok Task", "info", f"Executing {action} for order {order_id}")
        
        # Simulate
        time.sleep(random.uniform(2, 5))
        
        # TODO: Implement TikTok automation
        # Options: TikTok API, Playwright automation
        
        log_action("TikTok Task", "success", f"[SIMULATED] {action} on {target}")
        return {
            "success": True,
            "order_id": order_id,
            "account": account,
            "action": action,
            "simulated": True
        }
    
    def execute_twitter_task(self, order: Dict) -> Dict:
        """Execute Twitter/X task"""
        order_id = order.get('id')
        action = order.get('action')
        target = order.get('target')
        account = order.get('account')
        
        log_action("Twitter Task", "info", f"Executing {action} for order {order_id}")
        
        # Simulate
        time.sleep(random.uniform(2, 5))
        
        # TODO: Implement Twitter automation
        # Options: Twitter API v2, tweepy library
        
        log_action("Twitter Task", "success", f"[SIMULATED] {action} on {target}")
        return {
            "success": True,
            "order_id": order_id,
            "account": account,
            "action": action,
            "simulated": True
        }
    
    def execute_youtube_task(self, order: Dict) -> Dict:
        """Execute YouTube task"""
        order_id = order.get('id')
        action = order.get('action')
        target = order.get('target')
        account = order.get('account')
        
        log_action("YouTube Task", "info", f"Executing {action} for order {order_id}")
        
        # Simulate
        time.sleep(random.uniform(3, 8))
        
        # TODO: Implement YouTube automation
        # Options: YouTube Data API, Playwright for watch time
        
        log_action("YouTube Task", "success", f"[SIMULATED] {action} on {target}")
        return {
            "success": True,
            "order_id": order_id,
            "account": account,
            "action": action,
            "simulated": True
        }
    
    def execute_telegram_task(self, order: Dict) -> Dict:
        """Execute Telegram task"""
        order_id = order.get('id')
        action = order.get('action')
        target = order.get('target')
        account = order.get('account')
        
        log_action("Telegram Task", "info", f"Executing {action} for order {order_id}")
        
        # Simulate
        time.sleep(random.uniform(2, 4))
        
        # TODO: Implement Telegram automation
        # Options: Telethon, Pyrogram libraries
        
        log_action("Telegram Task", "success", f"[SIMULATED] {action} on {target}")
        return {
            "success": True,
            "order_id": order_id,
            "account": account,
            "action": action,
            "simulated": True
        }
    
    def execute_order(self, order: Dict, platform: str) -> Dict:
        """
        Execute single order based on platform
        
        Returns:
        {
            "success": True/False,
            "order_id": 123,
            "account": "username",
            "action": "like",
            "simulated": True/False,
            "error": "..." (if failed)
        }
        """
        platform_lower = platform.lower()
        
        if platform_lower == 'instagram':
            return self.execute_instagram_task(order)
        elif platform_lower == 'tiktok':
            return self.execute_tiktok_task(order)
        elif platform_lower == 'twitter':
            return self.execute_twitter_task(order)
        elif platform_lower == 'youtube':
            return self.execute_youtube_task(order)
        elif platform_lower == 'telegram':
            return self.execute_telegram_task(order)
        else:
            log_action("Task Executor", "error", f"Unsupported platform: {platform}")
            return {"success": False, "error": f"Unsupported platform: {platform}"}
    
    def run_batch(self, service_id: int, platform: str, batch_size: int = 10) -> Dict:
        """
        Run batch task execution
        
        Workflow:
        1. Get orders from API (up to batch_size)
        2. Execute each order
        3. Collect successful completions
        4. Report completions to API (batch)
        
        Returns:
        {
            "total_fetched": 10,
            "total_executed": 8,
            "total_reported": 8,
            "failed": 2,
            "earnings": 0.008
        }
        """
        accounts = self.get_registered_accounts(platform)
        
        if not accounts:
            log_action("Batch Executor", "error", f"No accounts registered for {platform}")
            return {
                "success": False,
                "error": f"No accounts registered for {platform}"
            }
        
        # Step 1: Get orders
        log_action("Batch Executor", "info", f"Fetching {batch_size} orders for {platform}...")
        orders_result = self.api_client.get_orders(service_id, accounts, limit=batch_size)
        
        if not orders_result.get('success'):
            error = orders_result.get('error', 'Unknown error')
            log_action("Batch Executor", "error", f"Failed to fetch orders: {error}")
            return {"success": False, "error": error}
        
        orders = orders_result.get('data', {}).get('orders', [])
        skipped = orders_result.get('data', {}).get('skipped', [])
        
        if not orders:
            log_action("Batch Executor", "info", "No orders available (empty queue)")
            return {
                "success": True,
                "total_fetched": 0,
                "total_executed": 0,
                "total_reported": 0,
                "failed": 0,
                "earnings": 0.0
            }
        
        log_action("Batch Executor", "success", f"Fetched {len(orders)} orders, {len(skipped)} skipped")
        
        # Step 2: Execute orders
        completed = []
        failed = []
        
        for order in orders:
            result = self.execute_order(order, platform)
            
            if result.get('success'):
                completed.append({
                    "order_id": order['id'],
                    "account": order['account']
                })
            else:
                failed.append({
                    "order_id": order['id'],
                    "error": result.get('error', 'Unknown error')
                })
        
        log_action("Batch Executor", "info", f"Executed: {len(completed)} success, {len(failed)} failed")
        
        # Step 3: Report completions
        if completed:
            report_result = self.api_client.report_completions(completed)
            
            if report_result.get('success'):
                settled = report_result.get('data', {}).get('settled', [])
                total_reward = sum(s.get('reward', 0) for s in settled)
                
                log_action("Batch Executor", "success", f"Reported {len(settled)} completions, earned ${total_reward:.4f}")
                
                return {
                    "success": True,
                    "total_fetched": len(orders),
                    "total_executed": len(completed),
                    "total_reported": len(settled),
                    "failed": len(failed),
                    "earnings": total_reward,
                    "details": settled
                }
            else:
                error = report_result.get('error', 'Unknown error')
                log_action("Batch Executor", "error", f"Failed to report: {error}")
                return {
                    "success": False,
                    "error": f"Report failed: {error}",
                    "completed_but_not_reported": len(completed)
                }
        else:
            return {
                "success": True,
                "total_fetched": len(orders),
                "total_executed": 0,
                "total_reported": 0,
                "failed": len(failed),
                "earnings": 0.0
            }


# Global instance
_executor = None

def get_task_executor(api_client):
    """Get or create global task executor instance"""
    global _executor
    if _executor is None:
        _executor = TaskExecutor(api_client)
    return _executor
