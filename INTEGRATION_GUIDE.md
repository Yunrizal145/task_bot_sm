# Integration Guide: pywinauto dengan PR.Social Bot

## Quick Start

### 1. Update Dependencies

```bash
cd /home/ubuntu/task_bot_sm
pip install -r requirements.txt
```

### 2. Test pywinauto Connection (WAJIB)

**PENTING:** Sebelum jalankan bot, pastikan Chrome sudah running dan sudah login Instagram!

```bash
# Buka Chrome manual (Windows)
# Login Instagram di Chrome tersebut (sekali saja)

# Test koneksi
python modules/instagram_pywinauto.py
```

Output yang diharapkan:
```
[PASS] Chrome is running
[PASS] Connected to Chrome
[PASS] Navigated to Instagram
[PASS] Logged in to Instagram
```

### 3. Jalankan PR.Social Bot dengan pywinauto

```bash
python run_pr_social_bot.py
```

Bot akan otomatis detect Windows dan gunakan pywinauto.

---

## Mode Selection

### Automatic (Recommended)

Bot otomatis pilih backend terbaik:
- **Windows** → pywinauto (bypass Instagram detection)
- **Linux/macOS** → playwright (fallback)

```python
from modules.instagram import get_instagram_backend

# Auto-detect
BackendClass = get_instagram_backend(mode="auto")
ig = BackendClass()
```

### Manual Mode

Force specific backend:

```python
# Force pywinauto (Windows only)
BackendClass = get_instagram_backend(mode="pywinauto")
ig = BackendClass()

# Force playwright (all platforms)
BackendClass = get_instagram_backend(mode="playwright")
ig = BackendClass(use_cdp=False, headless=False)

# Force instagrapi (Private API)
BackendClass = get_instagram_backend(mode="instagrapi")
ig = BackendClass(username="...", password="...")
```

---

## Architecture Changes

### File Structure

```
task_bot_sm/
├── modules/
│   ├── instagram.py                 # ✅ UPDATED: Backend routing
│   ├── instagram_playwright.py      # Existing: Playwright automation
│   ├── instagram_instagrapi.py      # Existing: Private API
│   └── instagram_pywinauto.py       # ✨ NEW: Windows UI Automation
├── pr_social_task_bot.py            # Core bot (supports all backends)
├── requirements.txt                 # ✅ UPDATED: Added pywinauto deps
├── PYWINAUTO_SETUP.md               # ✨ NEW: Setup guide
└── INTEGRATION_GUIDE.md             # ✨ NEW: This file
```

### Backend Routing Flow

```
pr_social_task_bot.py
    ↓
modules/instagram.py (routing)
    ↓
    ├─→ instagram_pywinauto.py    (Windows, anti-detection)
    ├─→ instagram_playwright.py   (Cross-platform, fast)
    └─→ instagram_instagrapi.py   (Private API, high-volume)
```

---

## Code Examples

### Example 1: Follow User (pywinauto)

```python
from modules.instagram_pywinauto import InstagramPywinauto

ig = InstagramPywinauto()

# Connect to existing Chrome
if not ig.connect_to_chrome():
    print("Chrome not running!")
    exit(1)

# Follow user
success = ig.follow_user("targetusername")

if success:
    print("Follow successful!")
else:
    print("Follow failed")

ig.close()
```

### Example 2: Like Multiple Posts

```python
import time
import random

ig = InstagramPywinauto()
ig.connect_to_chrome()

post_urls = [
    "https://www.instagram.com/p/POST1/",
    "https://www.instagram.com/p/POST2/",
    "https://www.instagram.com/p/POST3/",
]

for post_url in post_urls:
    ig.like_post(post_url)
    
    # Rate limiting (30-60 detik)
    delay = random.uniform(30, 60)
    print(f"Waiting {delay:.1f}s...")
    time.sleep(delay)

ig.close()
```

### Example 3: Comment with Random Delay

```python
import random

ig = InstagramPywinauto()
ig.connect_to_chrome()

comments = [
    "Great post! 🔥",
    "Love this! ❤️",
    "Amazing content! 👏",
]

post_url = "https://www.instagram.com/p/POSTID/"

# Random comment
comment = random.choice(comments)
ig.comment_on_post(post_url, comment)

# Wait 60-120 detik sebelum action berikutnya
time.sleep(random.uniform(60, 120))

ig.close()
```

---

## Migration dari Playwright CDP

### Before (Playwright - Terdeteksi)

```python
from modules.instagram_playwright import InstagramPlaywright

ig = InstagramPlaywright(
    username="user",
    password="pass",
    use_cdp=True,
    cdp_url="http://localhost:9223"
)

await ig.launch_browser()
await ig.login()  # ❌ OTP tidak sampai
await ig.follow_user("target")  # ❌ Terdeteksi
await ig.close()
```

### After (pywinauto - Bypass Detection)

```python
from modules.instagram_pywinauto import InstagramPywinauto

ig = InstagramPywinauto()

ig.connect_to_chrome()  # Connect ke Chrome existing (sudah login)
# ✅ Tidak perlu login - session sudah ada
ig.follow_user("target")  # ✅ Tidak terdeteksi
ig.close()
```

**Keuntungan:**
- ✅ Tidak perlu OTP (device trusted)
- ✅ Tidak terdeteksi Instagram
- ✅ Setup lebih simple (no CDP port, no profile copy)
- ✅ Session persistent (selama Chrome running)

---

## PR.Social Bot Integration

### Update `pr_social_task_bot.py`

Bot core sudah support pywinauto mode. Tinggal tambahkan parameter:

```python
class PRSocialTaskBot:
    def __init__(self, platform: str, browser_mode: str = 'existing', 
                 automation_backend: str = 'auto'):  # ← NEW parameter
        self.platform = platform
        self.browser_mode = browser_mode
        self.automation_backend = automation_backend  # pywinauto, playwright, auto
        
        # Auto-detect jika platform Instagram di Windows
        if self.automation_backend == 'auto':
            if platform == 'instagram' and sys.platform == 'win32':
                self.automation_backend = 'pywinauto'
            else:
                self.automation_backend = 'playwright'
```

### Task Execution

```python
async def execute_instagram_task(self, task_data: dict):
    """Execute Instagram task dengan backend yang sesuai"""
    
    if self.automation_backend == 'pywinauto':
        # Synchronous mode (pywinauto tidak async)
        ig = InstagramPywinauto()
        ig.connect_to_chrome()
        
        if task_data['type'] == 'follow':
            ig.follow_user(task_data['username'])
        elif task_data['type'] == 'like':
            ig.like_post(task_data['post_url'])
        elif task_data['type'] == 'comment':
            ig.comment_on_post(task_data['post_url'], task_data['comment'])
        
        ig.close()
    
    else:
        # Async mode (playwright)
        # ... existing playwright code ...
        pass
```

---

## Rate Limiting Best Practices

Instagram rate limits (agar tidak kena ban):

| Action | Hourly Limit | Recommended Delay |
|--------|--------------|-------------------|
| Follow | 100 | 30-60s |
| Like | 200 | 15-30s |
| Comment | 50 | 60-120s |
| DM | 20 | 180-300s |

### Implementation

```python
import random
import time

class SafeInstagramBot:
    def __init__(self):
        self.ig = InstagramPywinauto()
        self.ig.connect_to_chrome()
        
        # Rate limit counters
        self.follow_count = 0
        self.like_count = 0
        self.comment_count = 0
    
    def safe_follow(self, username: str):
        """Follow dengan rate limiting"""
        if self.follow_count >= 100:
            print("Hourly follow limit reached (100). Wait 1 hour.")
            return False
        
        self.ig.follow_user(username)
        self.follow_count += 1
        
        # Random delay
        delay = random.uniform(30, 60)
        print(f"Waiting {delay:.1f}s...")
        time.sleep(delay)
        
        return True
    
    def reset_counters(self):
        """Reset counters setiap jam"""
        self.follow_count = 0
        self.like_count = 0
        self.comment_count = 0
```

---

## Troubleshooting

### ❌ "Chrome window not found"

**Diagnosa:**
```python
ig = InstagramPywinauto()
is_running = ig.is_chrome_running()
print(f"Chrome running: {is_running}")
```

**Solusi:** Buka Chrome manual sebelum jalankan bot.

### ❌ "Element not found"

Instagram UI berubah. Update selector:

```python
# Fallback: gunakan keyboard shortcut
ig.chrome_window.set_focus()
send_keys("l")  # Like shortcut
```

### ⚠️ Bot tidak bisa minimize Chrome

**Normal behavior.** Windows UI Automation butuh window visible.

**Workaround:**
- Jalankan bot di dedicated monitor/desktop
- Gunakan Virtual Desktop (Windows 10+)
- Run bot di Windows VM/VPS dengan RDP

---

## Monitoring & Logging

### Enable Full Logging

```python
import logging

ig = InstagramPywinauto()
ig.logger.setLevel(logging.DEBUG)

# File handler
fh = logging.FileHandler('instagram_bot.log')
fh.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
fh.setFormatter(formatter)
ig.logger.addHandler(fh)
```

### Performance Metrics

```python
import time

start = time.time()

ig.follow_user("targetuser")

duration = time.time() - start
print(f"Follow action took {duration:.2f}s")
```

### Screenshot on Error

```python
try:
    ig.follow_user("targetuser")
except Exception as e:
    ig.take_screenshot(f"error_{int(time.time())}.png")
    print(f"Error screenshot saved")
    raise
```

---

## Next Steps

1. ✅ Install dependencies: `pip install -r requirements.txt`
2. ✅ Buka Chrome + login Instagram (manual)
3. ✅ Test: `python modules/instagram_pywinauto.py`
4. ✅ Integrate dengan PR.Social bot
5. ✅ Setup rate limiting
6. ✅ Monitor logs dan metrics

---

## Support

- **GitHub Issues:** https://github.com/Yunrizal145/task_bot_sm/issues
- **Documentation:**
  - Setup: `PYWINAUTO_SETUP.md`
  - Integration: `INTEGRATION_GUIDE.md` (this file)
  - Code: `modules/instagram_pywinauto.py`

---

**Version:** 1.0.0  
**Last Updated:** 2027-01-01  
**Maintainer:** Yunrizal145
