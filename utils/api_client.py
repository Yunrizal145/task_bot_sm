"""
PR.Social Worker API Client
Koneksi ke PR.Social Worker API untuk bot operator
Documentation: https://api.pr.social/docs/worker
"""
import os
import json
import requests
from typing import Dict, List, Optional
from utils.logger import log_action

# PR.Social Worker API Base URL
API_BASE_URL = "https://api.pr.social/api/v1"

# Config file untuk menyimpan API credentials
CONFIG_FILE = "config.json"


class PRSocialAPI:
    """Client untuk PR.Social Worker API"""
    
    def __init__(self):
        self.base_url = API_BASE_URL
        self.api_token = None
        self.session = requests.Session()
        self.load_config()
    
    def load_config(self):
        """Load API token dari config.json"""
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r') as f:
                    config = json.load(f)
                    # Try both field names for backward compatibility
                    self.api_token = config.get('pr_social_api_token') or config.get('api_key')
            except Exception as e:
                log_action("API Config", "error", f"Failed to load config: {e}")
    
    def save_config(self, api_token: str):
        """Simpan API token ke config.json"""
        try:
            config = {}
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, 'r') as f:
                    config = json.load(f)
            
            config['pr_social_api_token'] = api_token
            
            with open(CONFIG_FILE, 'w') as f:
                json.dump(config, f, indent=4)
            
            self.api_token = api_token
            return True
        except Exception as e:
            log_action("API Config", "error", f"Failed to save config: {e}")
            return False
    
    def is_authenticated(self) -> bool:
        """Check apakah API token sudah diset"""
        return self.api_token is not None and self.api_token.startswith('prsa_')
    
    def _request(self, method: str, endpoint: str, params: Optional[Dict] = None, data: Optional[Dict] = None) -> Dict:
        """
        Generic HTTP request handler
        PR.Social API menggunakan api_token sebagai query parameter
        """
        try:
            # Add api_token to query params
            if params is None:
                params = {}
            params['api_token'] = self.api_token
            
            url = f"{self.base_url}/{endpoint}"
            
            if method.upper() == 'GET':
                response = self.session.get(url, params=params)
            elif method.upper() == 'POST':
                response = self.session.post(url, params=params, json=data)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            # PR.Social returns errors with HTTP 200 as {"error": "..."}
            result = response.json()
            
            # Check for business errors
            if 'error' in result:
                log_action("API Request", "error", f"{method} {endpoint}: {result['error']}")
                return {"success": False, "error": result['error'], "retry_after": result.get('retry_after')}
            
            return {"success": True, "data": result}
        
        except requests.exceptions.RequestException as e:
            log_action("API Request", "error", f"{method} {endpoint}: {e}")
            return {"error": str(e), "success": False}
        except json.JSONDecodeError as e:
            log_action("API Request", "error", f"{method} {endpoint}: Invalid JSON response")
            return {"error": "Invalid JSON response", "success": False}
    
    # ===== Health Check =====
    def health_check(self) -> Dict:
        """
        Check API health (no auth required)
        GET /health
        """
        try:
            url = f"{self.base_url}/health"
            response = self.session.get(url, timeout=5)
            return {"success": True, "status": "ok", "data": response.json()}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ===== Services =====
    def get_services(self) -> Dict:
        """
        Ambil daftar services yang tersedia
        GET /services
        
        Response:
        {
            "response": [
                {
                    "id": 7,
                    "name": "Instagram Likes",
                    "category": "instagram_like",
                    "platform": "instagram",
                    "action": "like",
                    "reward": 0.001,
                    "available": 1250,
                    "delay": 15
                }
            ]
        }
        """
        return self._request('GET', 'services')
    
    # ===== Get Orders (Batch Mode - Recommended) =====
    def get_orders(self, service_id: int, accounts: List[str], limit: int = 200) -> Dict:
        """
        Ambil batch orders untuk multiple accounts (up to 200)
        POST /getOrders
        
        Args:
            service_id: ID service dari /services
            accounts: List of account identities (usernames)
            limit: Max orders to fetch (default 200, max 200)
        
        Request body:
        {
            "service_id": 7,
            "accounts": ["user_one", "user_two"],
            "limit": 50
        }
        
        Response:
        {
            "ok": true,
            "orders": [
                {
                    "id": 217931,
                    "account": "user_one",
                    "action": "like",
                    "target": "https://instagram.com/p/ABC123/",
                    "reward": 0.001
                }
            ],
            "skipped": ["user_two"]
        }
        """
        data = {
            "service_id": service_id,
            "accounts": accounts[:limit],  # Limit to 200
            "limit": min(limit, 200)
        }
        return self._request('POST', 'getOrders', data=data)
    
    # ===== Get Single Order =====
    def get_order(self, service_id: int, account_identity: str) -> Dict:
        """
        Ambil 1 order untuk 1 account (classic single mode)
        GET /getOrder
        
        Args:
            service_id: ID service dari /services
            account_identity: Account username
        
        Response:
        {
            "response": {
                "id": 217931,
                "action": "like",
                "target": "https://instagram.com/p/ABC123/",
                "reward": 0.001,
                "platform": "instagram"
            }
        }
        or {"error": "empty", "retry_after": 60}
        """
        params = {
            "service_id": service_id,
            "account_identity": account_identity
        }
        return self._request('GET', 'getOrder', params=params)
    
    # ===== Report Completions (Batch) =====
    def report_completions(self, reports: List[Dict]) -> Dict:
        """
        Submit batch completion reports (up to 500)
        POST /report
        
        Args:
            reports: List of completion reports, each:
                {
                    "order_id": 217931,
                    "account": "user_one"
                }
        
        Response:
        {
            "ok": true,
            "settled": [
                {
                    "order_id": 217931,
                    "account": "user_one",
                    "reward": 0.001,
                    "status": "paid"
                }
            ]
        }
        """
        data = {"reports": reports[:500]}  # Max 500
        return self._request('POST', 'report', data=data)
    
    # ===== Check Single Order =====
    def check_order(self, order_id: int, account_identity: str) -> Dict:
        """
        Confirm single order completion
        GET /check
        
        Args:
            order_id: Order ID from /getOrder
            account_identity: Account that completed the order
        
        Response:
        {"ok": true, "reward": 0.001}
        or {"ok": true, "status": "on_check"} for Instagram likes/follows
        """
        params = {
            "order_id": order_id,
            "account_identity": account_identity
        }
        return self._request('GET', 'check', params=params)
    
    # ===== Ignore Order =====
    def ignore_order(self, order_id: int, account_identity: str) -> Dict:
        """
        Release order without completing (account cannot take this order for ~24h)
        GET /ignore
        """
        params = {
            "order_id": order_id,
            "account_identity": account_identity
        }
        return self._request('GET', 'ignore', params=params)
    
    # ===== Cancel Order =====
    def cancel_order(self, order_id: int, account_identity: str) -> Dict:
        """
        Cancel order due to broken/dead link
        GET /cancel
        """
        params = {
            "order_id": order_id,
            "account_identity": account_identity
        }
        return self._request('GET', 'cancel', params=params)
    
    # ===== Account Management =====
    def add_accounts(self, platform: str, usernames: List[str]) -> Dict:
        """
        Link account fleet to your API key
        POST /accounts/add
        
        Args:
            platform: instagram, tiktok, telegram, youtube, twitter, etc
            usernames: List of usernames (max 1000)
        
        Request body:
        {
            "platform": "instagram",
            "usernames": ["user_one", "user_two"]
        }
        
        Response:
        {
            "ok": true,
            "added": ["user_one"],
            "already_yours": ["user_two"],
            "check_queued": 1
        }
        """
        data = {
            "platform": platform,
            "usernames": usernames[:1000]  # Max 1000
        }
        return self._request('POST', 'accounts/add', data=data)
    
    def get_account_limits(self, platform: str, usernames: List[str]) -> Dict:
        """
        Check account pace limits and availability
        POST /accounts/limits
        
        Response:
        {
            "response": {
                "user_one": {
                    "ready_at": null,
                    "hour_left": 25,
                    "day_left": 180
                }
            }
        }
        """
        data = {
            "platform": platform,
            "usernames": usernames[:1000]
        }
        return self._request('POST', 'accounts/limits', data=data)
    
    def unlink_accounts(self, platform: str, usernames: List[str]) -> Dict:
        """
        Unlink accounts from your API key
        POST /accounts/unlink
        """
        data = {
            "platform": platform,
            "usernames": usernames[:1000]
        }
        return self._request('POST', 'accounts/unlink', data=data)
    
    # ===== Instagram Confirmation =====
    def instagram_confirm_status(self, usernames: List[str]) -> Dict:
        """
        Check Instagram account confirmation status
        GET /accounts/confirm
        
        Response:
        {
            "response": {
                "user_one": {
                    "state": "confirmed",
                    "confirmed_at": "2026-01-01 12:00:00"
                }
            }
        }
        """
        params = {"usernames": ",".join(usernames[:100])}
        return self._request('GET', 'accounts/confirm', params=params)
    
    # ===== Helper: Get Statistics =====
    def get_statistics(self) -> Dict:
        """
        Get worker statistics by aggregating services data
        Returns summary of available orders per platform
        """
        services_result = self.get_services()
        
        if not services_result.get('success'):
            return {"success": False, "error": services_result.get('error')}
        
        services = services_result.get('data', {}).get('response', [])
        
        stats = {
            "instagram": {"available": 0, "services": 0},
            "tiktok": {"available": 0, "services": 0},
            "youtube": {"available": 0, "services": 0},
            "twitter": {"available": 0, "services": 0},
            "telegram": {"available": 0, "services": 0},
            "total_available": 0
        }
        
        for service in services:
            platform = service.get('platform', 'unknown')
            available = service.get('available', 0)
            
            if platform in stats:
                stats[platform]['available'] += available
                stats[platform]['services'] += 1
            
            stats['total_available'] += available
        
        return {"success": True, "data": stats}


# Global instance
_api_client = None

def get_api_client() -> PRSocialAPI:
    """Get or create global API client instance"""
    global _api_client
    if _api_client is None:
        _api_client = PRSocialAPI()
    return _api_client
