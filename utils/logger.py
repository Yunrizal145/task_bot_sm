"""
Logger utility untuk Task Bot SM
Logging dan tracking aktivitas bot
"""
import os
import sys
import logging
from datetime import datetime

LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, f"task_bot_{datetime.now().strftime('%Y%m%d')}.log")

# Create logs directory jika tidak ada
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

# Setup UTF-8 encoding untuk Windows console
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except (AttributeError, ValueError):
        pass

# Setup logging with UTF-8 encoding
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def log_action(action: str, status: str, details: str = ""):
    """Log action untuk tracking - Windows safe ASCII symbols"""
    if status == "success":
        logger.info(f"[OK] {action}: {details}")
    elif status == "error":
        logger.error(f"[ERR] {action}: {details}")
    elif status == "info":
        logger.info(f"[INFO] {action}: {details}")
    else:
        logger.warning(f"[WARN] {action}: {details}")
