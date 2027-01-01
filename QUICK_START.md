# Quick Start Guide - Instagram Automation dengan pywinauto

## 🚀 2 Cara Menjalankan Bot

### Option 1: Standalone Instagram Bot (RECOMMENDED - SIMPLE)

**File:** `run_instagram_pywinauto.py`  
**Kelebihan:** Interactive, built-in rate limiting, user-friendly

```bash
python run_instagram_pywinauto.py
```

**Output:**
```
======================================================================
  INSTAGRAM AUTOMATION - pywinauto Mode
  Bypass CDP Detection with Windows UI Automation
======================================================================

⚠️  IMPORTANT:
  1. Chrome HARUS sudah running
  2. Chrome HARUS sudah login Instagram
  3. Window Chrome HARUS visible (tidak minimize)
======================================================================

[1/3] Checking if Chrome is running...
✅ Chrome is running

[2/3] Connecting to Chrome window...
✅ Connected to Chrome

[3/3] Checking Instagram login status...
✅ Instagram session detected

╔════════════════════════════════════════════╗
║           RATE LIMITING                    ║
╚════════════════════════════════════════════╝

  Enable rate limiting to avoid Instagram ban?
  (Recommended: Yes)

  Follow:  30-60s delay between actions
  Like:    15-30s delay between actions
  Comment: 60-120s delay between actions
  DM:      180-300s delay between actions

Enable rate limiting? (y/n) [y]: y

╔════════════════════════════════════════════╗
║          SELECT ACTION TYPE                ║
╚════════════════════════════════════════════╝

  1. Follow User
  2. Like Post
  3. Comment on Post
  4. Send Direct Message
  5. Test Connection Only
  0. Exit

Enter action (0-5): 1
Enter username to follow (without @): targetuser

======================================================================
Ready to execute. Press ENTER to continue...

[*] Following @targetuser...
✅ Successfully followed @targetuser

⏳ Rate limiting: waiting 45.3s before next action...
   (Press Ctrl+C to skip wait)

======================================================================
Do another action? (y/n): n

======================================================================
SESSION SUMMARY
======================================================================
  Total actions executed: 1
  Rate limiting: Enabled
======================================================================

✅ Session closed. Chrome will remain open.
```

---

### Option 2: PR.Social Full Bot (ADVANCED)

**File:** `run_pr_social_bot.py`  
**Kelebihan:** Multi-platform (Instagram, Twitter, YouTube, TikTok)

```bash
python run_pr_social_bot.py
```

**NOTE:** PR.Social bot masih pakai Playwright (async). Untuk Instagram dengan pywinauto, gunakan Option 1.

---

## 📋 Perbandingan

| | Option 1 (pywinauto) | Option 2 (PR.Social) |
|---|---|---|
| **File** | `run_instagram_pywinauto.py` | `run_pr_social_bot.py` |
| **Platform** | Instagram only | Instagram, Twitter, YouTube, TikTok |
| **Backend** | pywinauto (bypass detection) | Playwright (terdeteksi Instagram) |
| **Rate Limiting** | ✅ Built-in | ⚠️ Manual |
| **User Interface** | ✅ Interactive, step-by-step | ✅ Interactive menu |
| **Complexity** | ✅ Simple | ⚠️ Advanced |
| **OTP Issue** | ✅ No OTP needed | ❌ OTP sering tidak sampai |

---

## 🎯 Workflow Recommended

### Daily Instagram Automation

```bash
# Morning: Follow users
python run_instagram_pywinauto.py
> Select: 1 (Follow User)
> Username: user1, user2, user3... (1 per 1 dengan delay)

# Afternoon: Like posts
python run_instagram_pywinauto.py
> Select: 2 (Like Post)
> URL: https://instagram.com/p/POST1/...

# Evening: Comment on posts
python run_instagram_pywinauto.py
> Select: 3 (Comment on Post)
> URL + Comment
```

### Batch Operations (Script)

Jika mau automate multiple actions, buat script Python:

```python
# batch_follow.py
from modules.instagram_pywinauto import InstagramPywinauto
import time
import random

users = ["user1", "user2", "user3", "user4", "user5"]

ig = InstagramPywinauto()
ig.connect_to_chrome()

for user in users:
    print(f"Following @{user}...")
    ig.follow_user(user)
    
    # Rate limiting
    delay = random.uniform(30, 60)
    print(f"Waiting {delay:.1f}s...")
    time.sleep(delay)

ig.close()
print("Done!")
```

---

## ⚠️ Troubleshooting

### ❌ "Chrome is not running"

**Solusi:**
```bash
# Buka Chrome manual dari Start Menu / Desktop icon
# Pastikan Chrome window terbuka
```

### ❌ "Failed to connect to Chrome"

**Solusi:**
1. Pastikan Chrome window TIDAK di-minimize
2. Tutup browser lain (Edge, Firefox)
3. Restart Chrome jika masih error

### ❌ "Could not verify Instagram login status"

**Solusi:**
1. Buka Instagram di Chrome: https://www.instagram.com
2. Login manual jika belum
3. Jalankan script lagi

### ⚠️ Instagram action tidak berhasil

**Diagnosa:**
- Element tidak ditemukan → Instagram UI berubah
- Rate limit hit → Tunggu 1 jam
- Account flagged → Stop automation 24-48 jam

**Fix:**
```python
# Take screenshot untuk debug
ig.take_screenshot("debug.png")
```

---

## 🔒 Rate Limiting Best Practices

| Action | Hourly Limit | Daily Limit | Recommended Delay |
|--------|--------------|-------------|-------------------|
| Follow | 100 | 500 | 30-60s |
| Like | 200 | 1000 | 15-30s |
| Comment | 50 | 200 | 60-120s |
| DM | 20 | 100 | 180-300s |

**Important:**
- ✅ Jangan превышать hourly limits
- ✅ Spread actions throughout the day (jangan 500 follow dalam 1 jam)
- ✅ Mix actions (follow + like + comment, tidak follow saja)
- ✅ Simulate human sleep (aktif 8-12 jam/hari)
- ❌ Jangan follow lalu unfollow cepat (min 3 hari)

---

## 📊 Monitoring

### Check Instagram Account Health

**Signs of soft-ban:**
- Actions blocked dengan message "Try again later"
- Verification challenges sering muncul
- Reach/engagement drop significant

**Recovery:**
1. Stop automation 24-72 jam
2. Gunakan account manual (like, scroll, comment)
3. Jangan pakai automation tools lain
4. Resume dengan delay lebih panjang

### Logging

```python
# Enable debug logging
ig = InstagramPywinauto()
ig.logger.setLevel(logging.DEBUG)

# File handler
import logging
fh = logging.FileHandler('instagram_bot.log')
ig.logger.addHandler(fh)
```

---

## 🆘 Support

**Documentation:**
- Setup: `PYWINAUTO_SETUP.md`
- Integration: `INTEGRATION_GUIDE.md`
- Quick Start: `QUICK_START.md` (this file)

**GitHub:**
- Issues: https://github.com/Yunrizal145/task_bot_sm/issues
- Repo: https://github.com/Yunrizal145/task_bot_sm

**Test Connection:**
```bash
python modules/instagram_pywinauto.py
```

---

**Version:** 1.0.0  
**Last Updated:** 2027-01-01  
**Recommended:** Use `run_instagram_pywinauto.py` for Instagram automation
