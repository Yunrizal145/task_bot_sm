# PR.Social Task Bot - Setup Guide

## 🎯 Overview

Bot automation untuk PR.Social dashboard yang mengeksekusi task secara otomatis:
1. Login ke PR.Social
2. Ambil task dari dashboard
3. Buka direct link ke social media
4. Perform action (Follow/Like/Subscribe)
5. Verifikasi dan lanjut ke task berikutnya
6. Rest setiap 30 task (5 menit)

---

## 🌐 Browser Setup

### Option A: Existing Chrome (Recommended)

**Keuntungan:**
- ✅ Session Instagram/Twitter sudah login (tidak perlu login ulang)
- ✅ Cookies tersimpan
- ✅ 2FA tidak perlu lagi
- ✅ Terlihat lebih natural (existing profile)

**Setup untuk 2 Akun:**

#### Chrome Instance 1 (Akun Utama - Port 9222)
```bash
# Windows Command Prompt
chrome.exe --remote-debugging-port=9222

# Atau buka Chrome dengan flag:
# Settings → Advanced → Command Line (jika available)
# Atau buat shortcut dengan target:
# "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222
```

#### Chrome Instance 2 (Akun Testing - Port 9223)
```bash
# Windows Command Prompt (new window)
chrome.exe --remote-debugging-port=9223 --user-data-dir="C:\Users\YourName\AppData\Local\Google\Chrome\TestProfile"

# Atau simple (hanya port berbeda):
chrome.exe --remote-debugging-port=9223
```

**Login Instagram di Chrome 2:**
1. Buka Chrome dengan port 9223
2. Navigate ke instagram.com
3. Login dengan akun testing Anda
4. Jangan close browser! (Bot akan gunakan ini)

---

### Option B: New Chromium (Fresh Session)

**Keuntungan:**
- ✅ Fresh session (no conflicts)
- ❌ Harus login Instagram setiap kali

```bash
# Bot akan auto-launch Chromium
# Anda login manual ke Instagram saat browser buka
```

---

## 🚀 Quick Start

### Step 1: Setup Chrome (Recommended)

**Terminal 1 - Main Chrome:**
```bash
chrome.exe --remote-debugging-port=9222
```

**Terminal 2 - Testing Chrome:**
```bash
chrome.exe --remote-debugging-port=9223
```

**Login Instagram di Testing Chrome:**
- Navigate ke instagram.com
- Login dengan akun: 6285385411806
- Jangan close browser

---

### Step 2: Setup Credentials

**File:** `config.json` (already exists)

**Check:**
```json
{
  "pr_social": {
    "username": "alexandra14301@gmail.com",
    "password": "***"
  },
  "instagram": {
    "username": "6285385411806",
    "password": "***"
  }
}
```

---

### Step 3: Run Bot

```bash
# Activate venv
source venv/Scripts/activate

# Install dependencies (if needed)
pip install playwright

# Run
python run_pr_social_bot.py
```

---

## 🎮 Bot Menu

```
╔════════════════════════════════════════════╗
║     PR.SOCIAL TASK BOT                     ║
╚════════════════════════════════════════════╝

Select social media platform:
  1. Instagram
  2. Twitter
  3. YouTube
  4. TikTok
  0. Exit

Enter platform (0-4): 1

╔════════════════════════════════════════════╗
║          BROWSER CONNECTION MODE           ║
╚════════════════════════════════════════════╝

  1. Connect to Chrome - Port 9222 (default)
  2. Connect to Chrome - Port 9223 (testing account) ← Select this!
  3. Custom port (manual entry)
  4. Launch new Chromium (fresh session)

Enter mode (1-4): 2

Configuration Summary:
  Platform: Instagram
  Browser: Existing Chrome (Port 9223)
  Note: Make sure Chrome is running with --remote-debugging-port=9223

Start automation? (y/n): y

[INFO] Connecting to Chrome at localhost:9223...
[OK] Connected to existing Chrome!
[INFO] Starting PR.Social bot for Instagram...
[INFO] Navigating to PR.Social...
[INFO] Filling login form...
═══════════════════════════════════════════════
⏸️  CAPTCHA REQUIRED - Please solve it now!
═══════════════════════════════════════════════
Waiting 5 seconds for manual CAPTCHA solve...
After solving, bot will click login button automatically
═══════════════════════════════════════════════
[INFO] Clicking login button...
✅ Login successful! Logged in to PR.Social
```

---

## 📊 Bot Flow

```
1. Login PR.Social (CAPTCHA manual solve - 5s pause)
   ↓
2. Dashboard → Find task
   ↓
3. Click "Mulai"
   ├─ If slot available → continue step 4
   └─ If slot taken → Click "Tugas Berikutnya" → go back to step 2
   ↓
4. Direct link to Instagram/Twitter/YouTube opens
   ↓
5. Perform action (Follow/Like/Subscribe)
   ↓
6. Close tab → back to PR.Social
   ↓
7. Click "Check Follow" to verify
   ↓
8. Click "Lanjut ke Tugas Berikutnya"
   ↓
9. Wait 5-7 seconds (random, natural behavior)
   ↓
10. task_count++
    
    IF task_count % 30 == 0:
      Sleep 5 minutes
    
    GO BACK TO STEP 2
```

---

## 📝 Configuration

### config.json

```json
{
  "pr_social": {
    "username": "alexandra14301@gmail.com",
    "password": "your_password_here",
    "note": "Login credentials untuk PR.Social dashboard"
  },
  "instagram": {
    "username": "6285385411806",
    "password": "your_instagram_password",
    "note": "Instagram akun yang terdaftar di PR.Social"
  },
  "twitter": {
    "username": "your_twitter_username",
    "password": "your_twitter_password"
  },
  "youtube": {
    "email": "your_gmail@gmail.com",
    "password": "your_google_password"
  },
  "tiktok": {
    "username": "your_tiktok_username",
    "password": "your_tiktok_password"
  }
}
```

---

## 🔐 Security Notes

✅ `config.json` already in `.gitignore` (never committed)
✅ Credentials safe on local machine only
✅ Chrome session persistent (cookies saved)

---

## ⚠️ Troubleshooting

### "Failed to connect to Chrome"
```
Solution:
1. Make sure Chrome is running with --remote-debugging-port=9223
2. Check port is not in use: netstat -ano | findstr 9223
3. Try different port if needed
```

### "CAPTCHA solving timeout"
```
Solution:
1. When you see "CAPTCHA REQUIRED" message
2. Quickly click the CAPTCHA checkbox in PR.Social login page
3. Bot waits 5 seconds, then clicks login button
4. If you need more time, edit sleep(5) to sleep(10) in code
```

### "Task not found / Slot already taken"
```
Solution:
Bot automatically retries clicking "Tugas Berikutnya" to find available task
If all slots full, bot will keep trying
Normal behavior - patience!
```

### "Instagram login session expired"
```
Solution:
1. If using existing Chrome (port 9223)
2. Manually navigate to instagram.com in that Chrome
3. Login again
4. Run bot again - session will be reused
```

---

## 📊 Logs

**Location:** `logs/pr_social_instagram_*.log`

**Example:**
```
logs/pr_social_instagram_20261231_092030.log
logs/pr_social_twitter_20261231_092030.log
logs/pr_social_youtube_20261231_092030.log
```

**View latest log:**
```bash
# Windows Git Bash
ls -t logs/pr_social_instagram_*.log | head -1 | xargs cat
```

---

## 📈 Performance

**Typical session:**
- Task per 10-15 seconds (with 5-7s wait)
- 30 tasks = ~5 minutes
- Then 5-minute rest
- Resume automatically

**Limits:**
- ~50-60 tasks per hour (official PR.Social limit)
- Rest every 30 tasks (5 minutes)
- Total session: Until manual stop

---

## 🎓 Advanced Usage

### Custom Wait Times

Edit `pr_social_task_bot.py`:

```python
# Change wait time (5-7 seconds)
wait_time = random.uniform(5, 7)  # Change to custom range

# Change rest interval (every 30 tasks)
if self.task_count > 0 and self.task_count % 30 == 0:  # Change 30 to 15 or 60
```

### Different Port

**Menu option 3:**
```
Enter mode (1-4): 3
Enter custom port: 9224
```

### New Chromium Instance

**Menu option 4:**
```
Enter mode (1-4): 4
# Bot will launch fresh Chromium
# You login manually
```

---

## ✅ Verification Checklist

Before running:

- [ ] Chrome running with `--remote-debugging-port=9223`
- [ ] Instagram logged in at that Chrome instance
- [ ] `config.json` has pr_social credentials
- [ ] PR.Social dashboard accessible (open browser + check)
- [ ] Task available on PR.Social dashboard
- [ ] Python environment activated: `source venv/Scripts/activate`
- [ ] Ready to solve CAPTCHA manually

---

## 🚀 Ready?

```bash
# Terminal 1 - Start Chrome instances
chrome.exe --remote-debugging-port=9222
chrome.exe --remote-debugging-port=9223

# Terminal 2 - Run bot
source venv/Scripts/activate
python run_pr_social_bot.py

# Select: 1 (Instagram), 2 (Port 9223), y (start)
# When CAPTCHA shows: Solve it in 5 seconds
# Watch bot work!
```

**Let's go! 🚀**
