# Multi-Platform Credentials Setup

## 📂 Lokasi File

**File credentials:** `credentials.json`
**Lokasi:** `C:\Project AI Engineer\Bot Task SM PR\task_bot_sm\credentials.json`

**⚠️ PENTING:** File ini **git-ignored** (tidak akan di-commit ke GitHub)

---

## 📝 Cara Setup

### Step 1: Copy Template
```bash
cd "C:/Project AI Engineer/Bot Task SM PR/task_bot_sm"
cp credentials.json.template credentials.json
```

### Step 2: Edit credentials.json

Buka `credentials.json` dengan Notepad/VS Code dan isi dengan data Anda:

```json
{
  "tiktok": {
    "username": "actual_tiktok_username",
    "password": "***"
  },
  "twitter": {
    "username": "actual_twitter_username",
    "password": "***"
  },
  "youtube": {
    "email": "your_actual_email@gmail.com",
    "password": "***"
  },
  "telegram": {
    "phone": "+6285385411806",
    "api_id": "12345678",
    "api_hash": "abcdef1234567890abcdef1234567890"
  }
}
```

---

## 🔐 Credentials yang Dibutuhkan

### 1. TikTok
- **Username:** Username TikTok Anda (atau phone number)
- **Password:** Password TikTok
- **Cara dapat:** Sudah ada (login TikTok biasa)

### 2. Twitter/X
- **Username:** Username Twitter atau email
- **Password:** Password Twitter
- **Cara dapat:** Sudah ada (login Twitter biasa)

### 3. YouTube (Google Account)
- **Email:** Email Google/Gmail Anda
- **Password:** Password Google
- **Cara dapat:** Sudah ada (login Google biasa)
- **Note:** Mungkin perlu verifikasi 2FA saat login pertama kali

### 4. Telegram (Optional)
- **Phone:** Nomor HP terdaftar di Telegram (+62...)
- **API ID:** Dapat dari https://my.telegram.org/apps
- **API Hash:** Dapat dari https://my.telegram.org/apps
- **Cara dapat:**
  1. Buka https://my.telegram.org/apps
  2. Login dengan nomor HP Telegram
  3. Create new application
  4. Copy `api_id` dan `api_hash`

---

## 🧪 Testing dengan Browser Visible (headless=False)

### Jalankan Test:
```bash
# Pastikan venv aktif
source venv/Scripts/activate

# Install Playwright (jika belum)
pip install playwright
python -m playwright install chromium

# Run test dengan browser visible
python test_browser_headless_false.py
```

### Apa yang Terjadi:
1. Browser Chromium akan **terbuka** (Anda bisa lihat)
2. Script akan navigasi ke halaman login
3. **Anda login manual** via browser (60 detik)
4. Script akan melakukan action (like, follow, etc)
5. Browser tetap terbuka sampai test selesai

### Interactive Prompts:
```
Test TikTok? (y/n): y    # Ketik 'y' untuk test TikTok
Test Twitter? (y/n): y   # Ketik 'y' untuk test Twitter
Test YouTube? (y/n): n   # Ketik 'n' untuk skip YouTube
```

---

## 🔒 Security Best Practices

### DO's ✅
- ✅ Simpan `credentials.json` di local only
- ✅ Gunakan password manager untuk generate strong password
- ✅ Enable 2FA di semua platform
- ✅ Check `.gitignore` sudah ada `credentials.json`

### DON'Ts ❌
- ❌ Jangan commit `credentials.json` ke GitHub
- ❌ Jangan share file ini via chat/email
- ❌ Jangan screenshot isi file ini
- ❌ Jangan push file ini ke repository public

---

## 🛡️ Verify Git Ignore

```bash
# Check .gitignore
cat .gitignore | grep credentials

# Output harus ada:
# credentials.json

# Verify not tracked
git status | grep credentials
# (harus tidak muncul)
```

---

## 🎯 Test Workflow

### Full Test (Semua Platform):
```bash
python test_browser_headless_false.py
# Jawab 'y' untuk semua prompt
```

### Test Satu Platform:
```bash
python test_browser_headless_false.py
# Jawab 'y' hanya untuk platform yang ingin di-test
# Contoh: 'y' untuk TikTok, 'n' untuk yang lain
```

### Test Tanpa Browser (Simulation):
```bash
python modules/multi_platform_automation.py
# No credentials needed, full simulation
```

---

## ⚠️ Troubleshooting

### "credentials.json not found"
**Solution:** Create file manually
```bash
# Create dari template
cp credentials.json.template credentials.json
# Edit dengan data Anda
```

### "Browser not found"
**Solution:** Install Chromium
```bash
python -m playwright install chromium
```

### "Login failed"
**Solution:** 
1. Browser akan buka halaman login
2. Login manual dengan username/password
3. Solve CAPTCHA jika ada
4. Wait sampai login berhasil (home page muncul)

### "2FA required"
**Solution:**
1. Browser akan show 2FA prompt
2. Check HP/email untuk code
3. Masukkan code di browser
4. Script continue setelah login berhasil

---

## 📊 Platform Comparison

| Platform | Manual Login? | 2FA Support | Session Save? |
|----------|---------------|-------------|---------------|
| TikTok | Yes (60s wait) | Yes | Yes (cookies) |
| Twitter | Yes (60s wait) | Yes | Yes (cookies) |
| YouTube | Yes (30s wait) | Yes | Yes (cookies) |
| Telegram | No (API) | Yes (phone code) | Yes (session file) |

---

## 🚀 Ready to Test?

1. **Create credentials.json:**
   ```bash
   cp credentials.json.template credentials.json
   # Edit dengan data real
   ```

2. **Install dependencies:**
   ```bash
   pip install playwright
   python -m playwright install chromium
   ```

3. **Run test:**
   ```bash
   python test_browser_headless_false.py
   ```

4. **Login manual** saat browser buka (60 detik)

5. **Watch automation** bekerja!

---

## 📝 Notes

- **Headless=False:** Browser visible, bisa lihat action real-time
- **Headless=True:** Background (tidak ada browser window)
- **Manual Login:** Karena anti-bot detection, login manual lebih aman
- **Session Save:** Setelah login pertama, session tersimpan (login otomatis next time)

---

Sudah siap? Create `credentials.json` dan run test! 🚀
