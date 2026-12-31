"""
Telegram Automation Module
Standalone Telegram automation dengan Telethon library
API-based (no browser needed)
"""
import asyncio
import json
import os
import logging
from datetime import datetime

class TelegramAutomation:
    """Telegram automation dengan Telethon API"""
    
    def __init__(self):
        self.name = "Telegram"
        self.client = None
        self.logger = self._setup_logger()
        self.credentials_file = "credentials.json"
        self.session_name = "telegram_session"
        
    def _setup_logger(self):
        """Setup separate logger untuk Telegram"""
        log_dir = "logs"
        os.makedirs(log_dir, exist_ok=True)
        
        log_file = os.path.join(log_dir, f"telegram_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
        
        logger = logging.getLogger("Telegram")
        logger.setLevel(logging.DEBUG)
        
        fh = logging.FileHandler(log_file)
        fh.setLevel(logging.DEBUG)
        
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        fh.setFormatter(formatter)
        ch.setFormatter(formatter)
        
        logger.addHandler(fh)
        logger.addHandler(ch)
        
        return logger
    
    def _load_credentials(self) -> dict:
        """Load Telegram credentials"""
        if not os.path.exists(self.credentials_file):
            self.logger.error(f"{self.credentials_file} not found")
            raise FileNotFoundError(f"{self.credentials_file} not found")
        
        with open(self.credentials_file) as f:
            creds = json.load(f)
        
        telegram_creds = creds.get("telegram")
        if not telegram_creds:
            raise ValueError("Telegram credentials not found in credentials.json")
        
        return telegram_creds
    
    async def connect_client(self) -> bool:
        """Connect to Telegram with Telethon"""
        try:
            # Import here to avoid dependency error if not installed
            from telethon import TelegramClient
            
            creds = self._load_credentials()
            api_id = creds.get("api_id")
            api_hash = creds.get("api_hash")
            phone = creds.get("phone")
            
            if not api_id or not api_hash or not phone:
                self.logger.error("Telegram credentials incomplete")
                self.logger.info("Required: api_id, api_hash, phone")
                self.logger.info("Get from: https://my.telegram.org/apps")
                return False
            
            self.logger.info(f"Connecting to Telegram for: {phone}")
            
            self.client = TelegramClient(self.session_name, api_id, api_hash)
            await self.client.connect()
            
            # Check if authorized
            if not await self.client.is_user_authorized():
                self.logger.info("Not authorized, requesting code...")
                await self.client.send_code_request(phone)
                
                self.logger.info(f"Check your Telegram app for verification code")
                code = input("Enter verification code: ")
                
                await self.client.sign_in(phone, code)
                self.logger.info("✅ Signed in successfully!")
            else:
                self.logger.info("✅ Already authorized (session exists)")
            
            # Get self info
            me = await self.client.get_me()
            self.logger.info(f"Logged in as: {me.first_name} (@{me.username})")
            
            return True
            
        except ImportError:
            self.logger.error("Telethon not installed. Install: pip install telethon")
            return False
        except Exception as e:
            self.logger.error(f"Connection failed: {e}")
            return False
    
    async def perform_actions(self):
        """Perform Telegram automation actions"""
        try:
            self.logger.info("Performing Telegram automation actions...")
            
            # Get dialogs (chats)
            dialogs = await self.client.get_dialogs(limit=5)
            
            self.logger.info(f"Found {len(dialogs)} recent chats")
            
            for dialog in dialogs:
                self.logger.info(f"  - {dialog.name}")
            
            self.logger.info("\nTelegram automation ready for tasks:")
            self.logger.info("  - Send messages")
            self.logger.info("  - Join channels/groups")
            self.logger.info("  - React to messages")
            self.logger.info("  - Forward messages")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error during automation: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from Telegram"""
        if self.client:
            await self.client.disconnect()
            self.logger.info("Disconnected from Telegram")
    
    async def run(self) -> bool:
        """Main run method"""
        try:
            self.logger.info("=" * 70)
            self.logger.info(f"Starting {self.name} Automation")
            self.logger.info("=" * 70)
            
            # Connect
            if not await self.connect_client():
                return False
            
            # Perform actions
            if not await self.perform_actions():
                await self.disconnect()
                return False
            
            self.logger.info(f"{self.name} automation completed successfully!")
            self.logger.info("=" * 70)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}", exc_info=True)
            return False
            
        finally:
            await self.disconnect()
