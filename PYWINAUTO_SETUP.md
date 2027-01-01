# Instagram Automation dengan pywinauto

## Apa itu pywinauto?

**pywinauto** adalah library Python untuk **Windows UI Automation**. Berbeda dengan Playwright/Selenium yang menggunakan browser API (CDP/WebDriver), pywinauto mengontrol aplikasi melalui **Windows API** langsung.

### Keunggulan vs Playwright CDP

| Aspek | Playwright CDP | pywinauto |
|-------|----------------|-----------|
| **Detection** | ✅ Terdeteksi (`navigator.webdriver=true`, port 9223) | ❌ **TIDAK terdeteksi** (pakai Windows API) |
| **Input** | JavaScript injection | Keyboard/mouse fisik (SendInput Win32) |
| **Session** | Butuh copy profile + Local State | Langsung pakai Chrome existing dengan session aktif |
| **OTP** | Sering tidak sampai (device baru) | Tidak perlu (device sudah trusted) |
| **Visibility** | Bisa headless | **HARUS visible** (window Chrome terbuka) |
| **Speed** | Cepat (direct DOM) | Lambat (UI inspection) |

### Kenapa Instagram Tidak Block pywinauto?

Instagram mendeteksi automation dengan:
1. ✅ `navigator.webdriver` flag → **pywinauto bypass** (tidak pakai browser API)
2. ✅ CDP endpoint listening (`localhost:9223`) → **pywinauto bypass** (tidak butuh CDP)
3. ✅ Timing pattern (terlalu cepat) → **pywinauto lebih natural** (simulasi keyboard manusia)
4. ❌ Device fingerprint → **tidak kena** (pakai Chrome asli user = trusted device)

---

## Setup & Installation

### 1. Install Dependencies

```bash
pip install pywinauto psutil pywin32
```

### 2. Buka Chrome (Manual - SEKALI SAJA)

**PENTING:** Chrome harus **sudah running** dan **sudah login Instagram** sebelum jalankan bot.

```bash
# Windows: Buka Chrome biasa (double-click icon)
# Pastikan profile yang digunakan (misal: Profile 10) sudah login Instagram
```

### 3. Test Koneksi

```bash
cd /home/ubuntu/task_bot_sm
python modules/instagram_pywinauto.py
```

Output yang diharapkan:
```
======================================================================
INSTAGRAM PYWINAUTO TEST
======================================================================
IMPORTANT: Chrome HARUS sudah running dan sudah login Instagram!
======================================================================

[TEST 1] Check Chrome running...
Chrome detected: 15 processes
[PASS] Chrome is running

[TEST 2] Connect to Chrome window...
Connected to Chrome: Instagram • Photos and videos - Google Chrome
[PASS] Connected to Chrome

[TEST 3] Navigate to Instagram...
Navigating to: https://www.instagram.com
[PASS] Navigated to Instagram

[TEST 4] Check login status...
[PASS] Logged in to Instagram

[TEST 5] Take screenshot...
Screenshot saved: instagram_pywinauto_test.png
[PASS] Screenshot saved

======================================================================
TEST COMPLETE
======================================================================

Chrome will remain open (not closed by automation)
```

---

## Penggunaan

### Basic Usage

```python
from modules.instagram_pywinauto import InstagramPywinauto

# Initialize (tanpa launch browser - connect ke existing)
ig = InstagramPywinauto()

# Connect ke Chrome yang sudah running
ig.connect_to_chrome()

# Navigate ke Instagram
ig.navigate_to_url("https://www.instagram.com")

# Follow user
ig.follow_user("targetusername")

# Like post
ig.like_post("https://www.instagram.com/p/POSTID/")

# Comment on post
ig.comment_on_post(
    "https://www.instagram.com/p/POSTID/",
    "Nice post! 🔥"
)

# Send DM
ig.send_dm("targetusername", "Hello!")

# Cleanup (tidak close Chrome)
ig.close()
```

### Integration dengan PR.Social Bot

File `pr_social_task_bot.py` sekarang support mode `pywinauto`:

```python
from pr_social_task_bot import PRSocialTaskBot

# Initialize dengan mode pywinauto
bot = PRSocialTaskBot(
    platform="instagram",
    browser_mode="pywinauto"  # NEW: pywinauto mode
)

# Bot akan connect ke Chrome existing (tidak launch baru)
await bot.setup_browser()

# Execute tasks seperti biasa
# ...
```

---

## Workflow Bot dengan pywinauto

### Skenario: Instagram Follow Task

**Before (Playwright CDP - BLOCKED):**
```
1. Launch Chrome dengan --remote-debugging-port=9223
2. Copy profile + Local State
3. Connect via CDP
4. Instagram deteksi port 9223 → BLOCK
5. OTP tidak sampai → GAGAL
```

**After (pywinauto - SUCCESS):**
```
1. User buka Chrome manual → login Instagram sekali
2. Bot connect via Windows UI Automation API
3. Instagram TIDAK deteksi automation (no CDP, no WebDriver flag)
4. Session sudah ada (trusted device) → NO OTP
5. Bot execute task → BERHASIL
```

---

## Troubleshooting

### ❌ Error: "Chrome window not found"

**Solusi:**
```bash
# Pastikan Chrome sedang running
# Windows: Buka Chrome dari Start Menu atau Desktop icon
```

### ❌ Error: "Chrome detected: 0 processes"

**Solusi:**
Chrome belum dibuka. Buka Chrome manual terlebih dahulu.

### ❌ Instagram tidak mau login via pywinauto

**Solusi:**
Login manual dulu di Chrome (sekali saja). Bot akan pakai session yang sudah ada.

### ⚠️ Bot lambat dibanding Playwright

**Normal.** pywinauto harus inspect UI layer (lebih lambat dari direct DOM). Trade-off untuk bypass detection.

### ⚠️ Window Chrome harus selalu visible?

**Ya.** pywinauto tidak bisa inspect element kalau window di-minimize atau hidden. Ini bukan bug, tapi limitasi Windows UI Automation API.

**Workaround:**
- Jalankan bot di dedicated Windows VM atau VPS dengan desktop
- Gunakan Remote Desktop jika running di server
- Jangan minimize Chrome window saat bot jalan

---

## Comparison Matrix

### Kapan Pakai Playwright vs pywinauto?

| Use Case | Playwright CDP | pywinauto |
|----------|----------------|-----------|
| **Instagram automation** | ❌ Detected | ✅ **Recommended** |
| **Scraping data cepat** | ✅ Fast | ❌ Slow |
| **Headless automation** | ✅ Supported | ❌ Not supported |
| **Background automation** | ✅ Can run background | ❌ Must be visible |
| **Anti-bot bypass** | ❌ Hard | ✅ **Natural** |
| **Development speed** | ✅ Fast (direct selectors) | ⚠️ Medium (UI inspection) |

**Kesimpulan:**
- **Instagram actions (follow, like, comment)** → Gunakan **pywinauto**
- **Scraping public data** → Gunakan Playwright (atau instagrapi Private API)
- **High-volume automation** → Gunakan instagrapi (Private API)

---

## FAQ

### Q: Apakah pywinauto hanya untuk Windows?

**A:** Ya, pywinauto hanya untuk Windows. Alternatif untuk Linux/macOS:
- **Linux:** `xdotool` (keyboard/mouse automation)
- **macOS:** `pyautogui` + `AppleScript`
- **Cross-platform:** `pyautogui` (tapi lebih fragile)

### Q: Apakah bot bisa running di background?

**A:** Tidak. Chrome window harus visible dan tidak di-minimize. Ini requirement dari Windows UI Automation API.

### Q: Berapa lama setup awal?

**A:** 
1. Install dependencies: 2 menit
2. Buka Chrome + login Instagram: 3 menit (sekali saja)
3. Test koneksi: 1 menit
**Total:** ~5-10 menit (one-time setup)

### Q: Apakah bisa running 24/7?

**A:** Ya, selama:
- Chrome tidak crash
- Windows session tidak logout
- Instagram account tidak kena ban (patuhi rate limits)

**Best practice:** Gunakan dedicated Windows VM/VPS dengan auto-restart Chrome jika crash.

---

## Advanced: Rate Limiting & Best Practices

Instagram punya rate limits untuk prevent spam:

| Action | Limit | Rekomendasi Delay |
|--------|-------|-------------------|
| Follow | ~100/hour | 30-60 detik antar follow |
| Like | ~200/hour | 15-30 detik antar like |
| Comment | ~50/hour | 60-120 detik antar comment |
| DM | ~20/hour | 180-300 detik antar DM |

**Implementasi di bot:**

```python
import random
import time

def safe_follow(ig, username):
    """Follow dengan rate limiting"""
    ig.follow_user(username)
    
    # Random delay (30-60 detik)
    delay = random.uniform(30, 60)
    print(f"Waiting {delay:.1f}s before next action...")
    time.sleep(delay)
```

**Tips agar tidak kena ban:**
1. ✅ Gunakan random delay (jangan fix interval)
2. ✅ Batasi total actions per hari (<500 follow/day)
3. ✅ Jangan follow lalu unfollow cepat (min 3 hari)
4. ✅ Variasi aktivitas (follow + like + comment, jangan follow saja)
5. ✅ Jangan automation 24/7 (simulate human sleep: aktif 8-10 jam/hari)

---

## Monitoring & Debugging

### Enable Debug Logging

```python
import logging

# Set log level ke DEBUG
ig = InstagramPywinauto()
ig.logger.setLevel(logging.DEBUG)

# Tambah file handler
fh = logging.FileHandler('instagram_pywinauto.log')
fh.setLevel(logging.DEBUG)
ig.logger.addHandler(fh)
```

### Take Screenshot saat Error

```python
try:
    ig.follow_user("targetusername")
except Exception as e:
    ig.take_screenshot(f"error_{int(time.time())}.png")
    raise
```

### Monitor Chrome Memory

```python
chrome_procs = ig.find_chrome_processes()
total_memory = 0
for proc in chrome_procs.values():
    total_memory += proc.memory_info().rss

print(f"Chrome memory: {total_memory / 1024**2:.0f} MB")

# Restart Chrome jika memory >2GB
if total_memory > 2 * 1024**3:
    print("Chrome using too much memory, restart recommended")
```

---

## Next Steps

1. ✅ Install dependencies: `pip install pywinauto psutil pywin32`
2. ✅ Test koneksi: `python modules/instagram_pywinauto.py`
3. ✅ Buka Chrome + login Instagram (manual, sekali saja)
4. ✅ Jalankan bot PR.Social dengan mode `pywinauto`
5. ✅ Monitor logs dan rate limits

**Support:**
- Issues: https://github.com/Yunrizal145/task_bot_sm/issues
- Docs: `/task_bot_sm/PYWINAUTO_SETUP.md` (this file)

---

**Created:** 2027-01-01  
**Version:** 1.0.0  
**Maintainer:** Yunrizal145
