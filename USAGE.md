# Task Bot SM - Multi-Platform Automation

## 🎯 Overview

Bot automation untuk 5 platform social media:
- ✅ TikTok (Browser automation)
- ✅ Twitter/X (Browser automation) 
- ✅ YouTube (Browser automation)
- ⏳ Instagram (Placeholder - waiting for Meta API fix)
- ✅ Telegram (API-based with Telethon)

**Execution Model:** Sequential (1 platform at a time)
**Browser:** Chromium (visible, headless=False)
**Logs:** Separate per platform

---

## 🚀 Quick Start

### 1. Setup Credentials

```bash
cd "C:/Project AI Engineer/Bot Task SM PR/task_bot_sm"
cp credentials.json.template credentials.json
notepad credentials.json  # Edit dengan data Anda
```

### 2. Install Dependencies

```bash
source venv/Scripts/activate  # Windows Git Bash
pip install playwright telethon
python -m playwright install chromium
```

### 3. Run Interactive Menu

```bash
python run_automation.py
```

---

## 📋 Interactive Menu

```
╔════════════════════════════════════════════╗
║          SELECT PLATFORM                   ║
╚════════════════════════════════════════════╝

  1. ✅ TikTok
  2. ✅ Twitter
  3. ✅ YouTube
  4. ⏳ Instagram
  5. ✅ Telegram
  6. 🚀 Run All (Sequential)
  0. ❌ Exit

Enter your choice (0-6): 
```

---

## 🎮 Usage Examples

### Run Single Platform

```bash
python run_automation.py
# Choose option 1-5
# Browser akan terbuka (visible)
# Login manual dalam 60 detik
# Automation berjalan
```

### Run All Sequential

```bash
python run_automation.py
# Choose option 6
# Semua platform dijalankan 1 by 1
# Prompt konfirmasi setelah setiap platform
```

### Direct Platform Execution

```bash
# TikTok only
python -c "from platforms.tiktok_automation import TikTokAutomation; import asyncio; asyncio.run(TikTokAutomation().run())"

# Twitter only
python -c "from platforms.twitter_automation import TwitterAutomation; import asyncio; asyncio.run(TwitterAutomation().run())"

# Instagram check (periodic)
python -c "from platforms.instagram_automation import InstagramAutomation; import asyncio; asyncio.run(InstagramAutomation().run())"
```

---

## 🔐 Credentials Structure

**File:** `credentials.json` (git-ignored)
**Location:** Project root

```json
{
  "tiktok": {
    "username": "your_tiktok_username",
    "password": "your_password"
  },
  "twitter": {
    "username": "your_twitter_username",
    "password": "your_password"
  },
  "youtube": {
    "email": "your_email@gmail.com",
    "password": "your_password"
  },
  "instagram": {
    "username": "your_instagram_username",
    "password": "your_password"
  },
  "telegram": {
    "phone": "+6285385411806",
    "api_id": "12345678",
    "api_hash": "your_api_hash_from_my_telegram_org"
  }
}
```

**Get Telegram Credentials:**
1. Visit https://my.telegram.org/apps
2. Login dengan nomor Telegram
3. Create new application
4. Copy `api_id` dan `api_hash`

---

## 📊 Platform Details

| Platform | Method | Browser | Manual Login | Status |
|----------|--------|---------|--------------|--------|
| TikTok | Playwright | Visible | 60s | ✅ Ready |
| Twitter | Playwright | Visible | 60s | ✅ Ready |
| YouTube | Playwright | Visible | 30s | ✅ Ready |
| Instagram | instagrapi | No browser | Auto | ⏳ Blocked (USDID) |
| Telegram | Telethon API | No browser | Phone code | ✅ Ready |

---

## 🛡️ Sequential Execution Benefits

### Why Sequential?

**❌ Parallel (old):**
- 3 browser sekaligus = resource intensive
- Error handling complex
- Anti-bot detection lebih tinggi
- Sulit debug

**✅ Sequential (new):**
- 1 browser at a time = efficient
- Clear error per platform
- More natural human-like behavior
- Easy debugging

### Error Isolation

```
Platform A Error:
  ❌ Twitter login failed (2FA needed)
  ⚠️ Logged to: logs/twitter_20261231_085605.log
  ✅ Script stops for Twitter only
  ✅ User can retry Twitter
  ✅ TikTok & YouTube tidak terpengaruh
```

---

## 📁 Project Structure

```
task_bot_sm/
├── run_automation.py              # 🎯 MAIN ENTRY POINT
├── platforms/
│   ├── __init__.py
│   ├── tiktok_automation.py       # TikTok standalone
│   ├── twitter_automation.py      # Twitter standalone
│   ├── youtube_automation.py      # YouTube standalone
│   ├── instagram_automation.py    # Instagram placeholder
│   └── telegram_automation.py     # Telegram standalone
├── credentials.json               # ⚠️ GIT-IGNORED (create from template)
├── credentials.json.template      # Template
├── logs/                          # Separate logs per platform
│   ├── tiktok_20261231_085605.log
│   ├── twitter_20261231_085610.log
│   ├── youtube_20261231_085615.log
│   ├── instagram_20261231_085620.log
│   └── telegram_20261231_085625.log
├── modules/                       # Legacy modules (reference)
├── utils/                         # API client utilities
└── SESSION_NOTES.md               # Development notes
```

---

## 📝 Logs

### Separate Logs per Platform

Setiap platform punya log file sendiri:

```
logs/tiktok_20261231_085605.log     # TikTok execution
logs/twitter_20261231_085610.log    # Twitter execution
logs/youtube_20261231_085615.log    # YouTube execution
```

**Log Format:**
```
2026-12-31 08:56:05 - TikTok - INFO - Starting TikTok Automation
2026-12-31 08:56:06 - TikTok - INFO - Credentials loaded for: username123
2026-12-31 08:56:07 - TikTok - INFO - Launching Chromium (headless=False)...
2026-12-31 08:56:10 - TikTok - INFO - Browser launched successfully
2026-12-31 08:56:11 - TikTok - INFO - Navigating to TikTok login page...
2026-12-31 08:56:15 - TikTok - INFO - Please login manually in the browser window
```

### View Logs

```bash
# Latest TikTok log
ls -t logs/tiktok_*.log | head -1 | xargs cat

# Latest Twitter log
ls -t logs/twitter_*.log | head -1 | xargs cat

# All logs today
ls logs/*_$(date +%Y%m%d)_*.log
```

---

## ⚠️ Instagram Status (Blocked)

**Current Issue:** Meta USDID Registration Failed

```
Error: ClientGraphqlError
Code: 4789001
Summary: USDID Registration Failed
Description: Registration failed. Please try again later.
```

**Root Cause:** Meta/Instagram changed internal auth API, instagrapi library not yet compatible.

**Solution:** Wait for instagrapi library update or Meta to fix.

**Monitoring:**
- GitHub: https://github.com/subzeroid/instagrapi/issues
- Run periodic checks: `python run_automation.py` → option 4

**Placeholder Ready:**
Script sudah siap untuk dijalankan berkala (daily/weekly) untuk check status Instagram.

---

## 🔄 Periodic Instagram Check

### Windows Task Scheduler

```bash
# Check Instagram setiap hari jam 9 pagi
schtasks /create /tn "Instagram Check" /tr "python C:\Project AI Engineer\Bot Task SM PR\task_bot_sm\run_automation.py" /sc daily /st 09:00
```

### Linux Cron

```bash
# Check Instagram setiap hari jam 9 pagi
0 9 * * * cd /path/to/task_bot_sm && python run_automation.py
```

### Manual Check

```bash
python -c "from platforms.instagram_automation import InstagramAutomation; import asyncio; asyncio.run(InstagramAutomation().run())"
```

---

## 🎯 Workflow Example

### Full Sequential Run

```
$ python run_automation.py

╔════════════════════════════════════════════╗
║          SELECT PLATFORM                   ║
╚════════════════════════════════════════════╝

Enter your choice (0-6): 6

[INFO] Running ALL Platforms (Sequential)

─────────────────────────────────────────────
[TikTok] Starting...

[INFO] Launching Chromium (headless=False)...
[INFO] Please login manually in the browser window
[INFO] Waiting 60 seconds for manual login...
[OK] Login successful!
[OK] TikTok automation completed!

Result Summary:
  Platform: TikTok
  Status: ✅ SUCCESS
  Duration: 72.5s

Continue to next platform? (y/n): y

─────────────────────────────────────────────
[Twitter] Starting...

[INFO] Launching Chromium (headless=False)...
[INFO] Please login manually in the browser window
...
```

---

## 🛠️ Troubleshooting

### "credentials.json not found"

```bash
cp credentials.json.template credentials.json
notepad credentials.json  # Edit dengan data real
```

### "Chromium not found"

```bash
python -m playwright install chromium
```

### "Module not found: telethon"

```bash
pip install telethon
```

### "Login failed / Still on login page"

- Login manual terlalu lama (>60s)
- CAPTCHA tidak diselesaikan
- 2FA code tidak dimasukkan
- **Solution:** Re-run script, login lebih cepat

### "Instagram USDID error"

- Known issue, Meta API changed
- Wait for instagrapi library update
- Run periodic checks

---

## 🎓 Advanced Usage

### Custom Timeout for Login

Edit platform file (e.g., `platforms/tiktok_automation.py`):

```python
# Change from 60s to 120s
await asyncio.sleep(120)  # was: 60
```

### Headless Mode (Background)

Edit platform file:

```python
self.headless = True  # was: False
```

### Add More Actions

Edit `perform_actions()` method in each platform file:

```python
async def perform_actions(self):
    # Add your custom automation here
    await self.page.goto("https://...")
    await self.page.click("button.like")
```

---

## 📊 Platform Capabilities

### TikTok
- ✅ Like videos
- ✅ Follow users
- ✅ Comment on videos
- ✅ Share videos
- ✅ View profiles

### Twitter
- ✅ Like tweets
- ✅ Retweet
- ✅ Follow users
- ✅ Quote tweet
- ✅ Reply to tweets

### YouTube
- ✅ Like videos
- ✅ Subscribe to channels
- ✅ Comment on videos
- ✅ Add to playlist
- ✅ Share videos

### Telegram
- ✅ Send messages
- ✅ Join channels/groups
- ✅ React to messages
- ✅ Forward messages
- ✅ Send media

### Instagram (when fixed)
- ⏳ Like posts
- ⏳ Follow users
- ⏳ Comment on posts
- ⏳ View stories
- ⏳ Send DMs

---

## 🔒 Security

✅ **credentials.json** in `.gitignore` (never committed)
✅ Separate logs per platform (no credential leaks)
✅ Manual login for sensitive accounts (2FA supported)
✅ Session persistence (login once, reuse session)

---

## 📈 Future Enhancements

- [ ] PR.Social API integration for task fetching
- [ ] Automated task execution based on PR.Social queue
- [ ] Webhook support for real-time task notifications
- [ ] Multi-account support (rotate accounts)
- [ ] Proxy support for IP rotation
- [ ] Captcha solver integration
- [ ] Advanced error recovery
- [ ] Task scheduling system

---

## 📞 Support

**Repository:** https://github.com/Yunrizal145/task_bot_sm
**Issues:** Create GitHub issue untuk bug reports
**Documentation:** See SESSION_NOTES.md untuk development history

---

## 📄 License

MIT License - Use for personal/commercial projects

---

**Last Updated:** 2026-12-31
**Version:** 2.0.0 (Sequential Execution Release)
