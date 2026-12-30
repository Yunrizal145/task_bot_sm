"""
Logger utility untuk Task Bot SM
Logging dan tracking aktivitas bot
"""
import os
import logging
from datetime import datetime

LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, f"task_bot_{datetime.now().strftime('%Y%m%d')}.log")

# Create logs directory jika tidak ada
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def log_action(action: str, status: str, details: str = ""):
    """Log action untuk tracking"""
    if status == "success":
        logger.info(f"✓ {action}: {details}")
    elif status == "error":
        logger.error(f"✗ {action}: {details}")
    elif status == "info":
        logger.info(f"ℹ {action}: {details}")
    else:
        logger.warning(f"⚠ {action}: {details}")
