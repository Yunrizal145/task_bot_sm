# ⚡ Quick Start - Windows Setup (5 Menit)

## 1️⃣ Download Latest

```bash
cd "C:/Project AI Engineer/Bot Task SM PR/task_bot_sm"
git pull origin master
```

## 2️⃣ Setup Credentials

```bash
# Copy template
cp credentials.json.template credentials.json

# Edit dengan Notepad
notepad credentials.json
```

**Isi dengan data Anda:**
```json
{
  "tiktok": {
    "username": "your_actual_tiktok",
    "password": "your_password"
  },
  "twitter": {
    "username": "your_actual_twitter",
    "password": "your_password"
  },
  "youtube": {
    "email": "your_gmail@gmail.com",
    "password": "your_password"
  },
  "telegram": {
    "phone": "+6285385411806",
    "api_id": "get_from_my_telegram_org",
    "api_hash": "get_from_my_telegram_org"
  }
}
```

## 3️⃣ Install Dependencies

```bash
# Activate venv
source venv/Scripts/activate

# Install
pip install playwright telethon
python -m playwright install chromium
```

## 4️⃣ Run Bot

```bash
python run_automation.py
```

## 5️⃣ Menu

```
  1. TikTok
  2. Twitter
  3. YouTube
  4. Instagram (blocked, placeholder)
  5. Telegram
  6. Run All (sequential)
  0. Exit

Enter: 1  (or 6 untuk run all)
```

---

## 🎯 What Happens

**Browser akan terbuka (Anda bisa lihat):**
1. Navigasi ke halaman login platform
2. **Anda login manual** (60 detik)
3. Script jalankan automation
4. Browser tetap terbuka sampai selesai
5. **Ask lanjut ke platform lain atau exit**

---

## 📝 Examples

### Run TikTok Only
```bash
python run_automation.py
# Choose: 1
```

### Run All Sequential (TikTok → Twitter → YouTube → Telegram)
```bash
python run_automation.py
# Choose: 6
# Ketik 'y' di setiap prompt untuk lanjut ke platform berikutnya
```

### Skip Instagram Check
```bash
python run_automation.py
# Choose: 1 (TikTok)
# Setelah TikTok selesai
# Choose: n (don't continue)
# Choose: 0 (exit)
```

---

## 🔄 Check Instagram Status

Jalankan periodic untuk check apakah Instagram sudah fixed:

```bash
python run_automation.py
# Choose: 4 (Instagram)
# Script akan coba login → log hasilnya
```

---

## 📊 Logs

Setiap platform generate log file terpisah:

```
logs/tiktok_20261231_085605.log
logs/twitter_20261231_085610.log
logs/youtube_20261231_085615.log
logs/telegram_20261231_085625.log
logs/instagram_20261231_085620.log  (error log)
```

**Check latest log:**
```bash
# Windows Git Bash
ls -t logs/tiktok_*.log | head -1 | xargs cat
```

---

## ⚠️ Troubleshooting

| Problem | Solution |
|---------|----------|
| "credentials.json not found" | `cp credentials.json.template credentials.json` |
| "Module not found: playwright" | `pip install playwright` |
| "Chromium not found" | `python -m playwright install chromium` |
| "Still on login page" | Login lebih cepat (dalam 60 detik) |
| "Instagram USDID error" | Expected, wait for Meta fix |
| "2FA required" | Complete di browser saat prompt |

---

## 🎓 Understand Sequential Execution

```
Old System (Parallel):
  Run automation.py
    ├─ Browser TikTok (login)  ← Jika error
    ├─ Browser Twitter (login)    maka sulit
    └─ Browser YouTube (login)    track error

New System (Sequential):
  Run automation.py
    ↓
  Choose platform 1
    ↓
  Run TikTok only (1 browser)
    ↓
  Ask "Continue?" (y/n)
    ↓
  Choose platform 2
    ↓
  Run Twitter only (1 browser)
    ↓
  Clear error tracking per platform
  Logs separate
```

**Benefits:**
- ✅ Clear error handling
- ✅ Lower resource usage (1 browser)
- ✅ Anti-bot friendly
- ✅ Easy debugging
- ✅ Reusable per-platform scripts

---

## 📋 Credentials Reference

### TikTok
- Username: Username TikTok atau phone number
- Password: Password TikTok biasa

### Twitter
- Username: Username Twitter atau email
- Password: Password Twitter biasa

### YouTube
- Email: Email Gmail Anda
- Password: Password Gmail (mungkin perlu app password)

### Telegram
- Phone: Nomor Telegram (+62...)
- API ID: Dari https://my.telegram.org/apps
- API Hash: Dari https://my.telegram.org/apps
  1. Buka https://my.telegram.org/apps
  2. Login dengan nomor HP Telegram
  3. Create new application
  4. Copy api_id dan api_hash

### Instagram
- Username: Username Instagram
- Password: Password Instagram
- Note: Currently blocked (Meta API issue)

---

## 🚀 That's It!

Sudah siap? Create `credentials.json` dan run!

```bash
source venv/Scripts/activate
python run_automation.py
```

Enjoy! 🎉
