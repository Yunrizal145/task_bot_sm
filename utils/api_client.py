"""
PR.Social API Client
Koneksi ke PR.Social API untuk fetch real data
"""
import os
import json
import requests
from typing import Dict, Optional
from utils.logger import log_action

# PR.Social API Base URL
API_BASE_URL = "https://api.pr.social/v1"  # Ganti dengan URL real dari PR.Social

# Config file untuk menyimpan API credentials
CONFIG_FILE = "config.json"


class PRSocialAPI:
    """Client untuk PR.Social API"""
    
    def __init__(self):
        self.base_url = API_BASE_URL
        self.api_key = None
        self.session = requests.Session()
        self.load_config()
    
    def load_config(self):
        """Load API credentials dari config.json"""
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r') as f:
                    config = json.load(f)
                    self.api_key = config.get('pr_social_api_key')
                    if self.api_key:
                        self.session.headers.update({
                            'Authorization': f'Bearer {self.api_key}',
                            'Content-Type': 'application/json'
                        })
            except Exception as e:
                log_action("API Config", "error", f"Failed to load config: {e}")
    
    def save_config(self, api_key: str):
        """Simpan API key ke config.json"""
        try:
            config = {}
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, 'r') as f:
                    config = json.load(f)
            
            config['pr_social_api_key'] = api_key
            
            with open(CONFIG_FILE, 'w') as f:
                json.dump(config, f, indent=4)
            
            self.api_key = api_key
            self.session.headers.update({
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            })
            return True
        except Exception as e:
            log_action("API Config", "error", f"Failed to save config: {e}")
            return False
    
    def is_authenticated(self) -> bool:
        """Check apakah API key sudah diset"""
        return self.api_key is not None
    
    def _request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Dict:
        """Generic HTTP request handler"""
        try:
            url = f"{self.base_url}/{endpoint}"
            
            if method.upper() == 'GET':
                response = self.session.get(url)
            elif method.upper() == 'POST':
                response = self.session.post(url, json=data)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            log_action("API Request", "error", f"{method} {endpoint}: {e}")
            return {"error": str(e), "success": False}
    
    # ===== Account Info =====
    def get_account_info(self) -> Dict:
        """
        Ambil informasi akun PR.Social
        
        Expected API endpoint: GET /account/info
        Response example:
        {
            "success": true,
            "data": {
                "username": "user123",
                "email": "user@example.com",
                "joined_date": "2026-01-01",
                "total_points": 1500
            }
        }
        """
        return self._request('GET', 'account/info')
    
    # ===== Tasks Management =====
    def get_tasks(self, platform: Optional[str] = None) -> Dict:
        """
        Ambil daftar tugas dari PR.Social
        
        Args:
            platform: Filter berdasarkan platform (instagram, tiktok, github, twitter)
        
        Expected API endpoint: GET /tasks?platform=instagram
        Response example:
        {
            "success": true,
            "data": {
                "pending": 5,
                "completed": 12,
                "failed": 1,
                "tasks": [
                    {
                        "id": "task_123",
                        "platform": "instagram",
                        "type": "follow",
                        "target": "@username",
                        "reward": 10,
                        "status": "pending"
                    }
                ]
            }
        }
        """
        endpoint = 'tasks'
        if platform:
            endpoint += f'?platform={platform}'
        return self._request('GET', endpoint)
    
    def submit_task(self, task_id: str, proof: Optional[Dict] = None) -> Dict:
        """
        Submit task completion ke PR.Social
        
        Args:
            task_id: ID task yang selesai dikerjakan
            proof: Optional bukti completion (screenshot URL, dll)
        
        Expected API endpoint: POST /tasks/submit
        Request body:
        {
            "task_id": "task_123",
            "proof": {
                "screenshot_url": "https://...",
                "timestamp": "2026-12-30T12:00:00Z"
            }
        }
        """
        data = {"task_id": task_id}
        if proof:
            data["proof"] = proof
        return self._request('POST', 'tasks/submit', data)
    
    # ===== Wallet Management =====
    def get_wallet_info(self) -> Dict:
        """
        Ambil informasi wallet/balance
        
        Expected API endpoint: GET /wallet/balance
        Response example:
        {
            "success": true,
            "data": {
                "balance": 1500.00,
                "currency": "IDR",
                "points": 350,
                "pending_withdrawal": 0.00
            }
        }
        """
        return self._request('GET', 'wallet/balance')
    
    def get_wallet_history(self, limit: int = 10) -> Dict:
        """
        Ambil riwayat transaksi wallet
        
        Expected API endpoint: GET /wallet/history?limit=10
        Response example:
        {
            "success": true,
            "data": {
                "transactions": [
                    {
                        "id": "tx_123",
                        "type": "reward",
                        "amount": 50.00,
                        "description": "Instagram Follow Task",
                        "timestamp": "2026-12-30T10:00:00Z"
                    }
                ]
            }
        }
        """
        return self._request('GET', f'wallet/history?limit={limit}')
    
    # ===== Platform Specific Actions =====
    def execute_instagram_action(self, action: str, target: str) -> Dict:
        """
        Eksekusi aksi Instagram melalui PR.Social
        
        Expected API endpoint: POST /actions/instagram
        Request body:
        {
            "action": "follow",
            "target": "@username"
        }
        """
        return self._request('POST', 'actions/instagram', {
            "action": action,
            "target": target
        })
    
    def execute_tiktok_action(self, action: str, target: str) -> Dict:
        """Eksekusi aksi TikTok melalui PR.Social"""
        return self._request('POST', 'actions/tiktok', {
            "action": action,
            "target": target
        })
    
    def execute_github_action(self, action: str, target: str) -> Dict:
        """Eksekusi aksi GitHub melalui PR.Social"""
        return self._request('POST', 'actions/github', {
            "action": action,
            "target": target
        })
    
    def execute_twitter_action(self, action: str, target: str) -> Dict:
        """Eksekusi aksi Twitter melalui PR.Social"""
        return self._request('POST', 'actions/twitter', {
            "action": action,
            "target": target
        })


# Global instance
_api_client = None

def get_api_client() -> PRSocialAPI:
    """Get or create global API client instance"""
    global _api_client
    if _api_client is None:
        _api_client = PRSocialAPI()
    return _api_client
