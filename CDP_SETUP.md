# Task Bot SM - CDP Setup Guide

## Perubahan Terbaru (2027-01-01)

**Fitur Baru:** Support Chrome DevTools Protocol (CDP) untuk reuse browser session yang sudah login Instagram.

### Kenapa Perlu CDP?

| Tanpa CDP | Dengan CDP |
|-----------|-----------|
| Launch browser baru setiap run | Connect ke Chrome existing |
| Harus login Instagram ulang | Pakai session yang sudah login |
| Cookies hilang setiap restart | Cookies persistent |
| Anti-bot detection sering trigger | Anti-bot detection lebih rendah |

## Setup CDP (Windows)

### Step 1: Launch Chrome dengan Remote Debugging

```bash
# Windows Git Bash atau PowerShell
start "" "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" `
  --remote-debugging-port=9223 `
  --user-data-dir="C:\Users\ASUSVIVOBOOK14X\AppData\Local\Google\Chrome\User Data" `
  --profile-directory="Profile 10" `
  --no-first-run `
  --no-default-browser-check
```

**Catatan:**
- Port `9223` bisa diganti (misal 9224, 9225) kalau sudah dipakai
- `Profile 10` sesuaikan dengan profile Chrome yang sudah login Instagram
- Jangan tutup Chrome selama bot running

### Step 2: Login Instagram di Chrome (Sekali Saja)

1. Buka `https://instagram.com` di Chrome yang baru launch
2. Login dengan akun Instagram
3. Biarkan Chrome tetap running

### Step 3: Enable CDP Mode

**Opsi A: Environment Variable (Recommended)**

```bash
# Windows Git Bash
export IG_USE_CDP=1
export IG_CDP_URL="http://localhost:9223"

# Jalankan bot
python run_pr_social_bot.py
```

**Opsi B: Modifikasi Langsung di Code**

Edit `modules/instagram_playwright.py` line ~250:

```python
ig = InstagramPlaywright(
    username=ig_username,
    password=ig_password,
    headless=False,
    timeout_ms=30000,
    use_cdp=True,  # ← UBAH KE True
    cdp_url="http://localhost:9223"
)
```

### Step 4: Verifikasi CDP Connection

```bash
# Test CDP endpoint
curl http://localhost:9223/json/version

# Output expected (jika berhasil):
# {
#   "Browser": "Chrome/120.0.6099.109",
#   "Protocol-Version": "1.3",
#   "User-Agent": "Mozilla/5.0...",
#   "webSocketDebuggerUrl": "ws://localhost:9223/devtools/browser/..."
# }
```

## Cara Pakai

### Mode 1: CDP Enabled (Reuse Session)

```bash
# Set environment variable
export IG_USE_CDP=1

# Run bot
python run_pr_social_bot.py

# Expected log:
# [INFO] Attempting to connect via CDP: http://localhost:9223
# [OK] Connected to Chrome via CDP
# [OK] Using existing context (with cookies from Chrome profile)
# [OK] CDP mode active - browser will not be closed on exit
```

### Mode 2: Normal Mode (Launch New Browser)

```bash
# Unset env var atau set ke 0
export IG_USE_CDP=0

# Run bot
python run_pr_social_bot.py

# Expected log:
# [INFO] Launching Chromium... (headless=False)
# [OK] Browser launched
```

### Mode 3: Auto-Fallback (CDP Gagal)

Jika CDP connection gagal (Chrome tidak running atau port salah), bot **otomatis fallback** ke mode launch baru:

```
[INFO] Attempting to connect via CDP: http://localhost:9223
[WARN] CDP connection failed: connect ECONNREFUSED
[INFO] Falling back to launching new browser...
[INFO] Launching Chromium... (headless=False)
[OK] Browser launched
```

## Troubleshooting

### "CDP connection failed: connect ECONNREFUSED"

**Penyebab:** Chrome tidak running atau port salah

**Solusi:**
```bash
# 1. Check apakah Chrome running
netstat -an | findstr :9223
# Jika kosong, Chrome belum launch

# 2. Kill Chrome lama
taskkill /IM chrome.exe /F

# 3. Launch ulang dengan remote debugging
start "" "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9223 ...
```

### "No existing context, creating new one (no cookies)"

**Penyebab:** Chrome baru launch, belum ada tab terbuka

**Solusi:**
1. Buka tab baru di Chrome (Ctrl+T)
2. Navigate ke `https://instagram.com`
3. Restart bot

### Bot Menutup Chrome Saya!

**Penyebab:** CDP mode tidak aktif

**Cek:**
```bash
echo $IG_USE_CDP  # Harus output "1"
```

**Fix:**
```bash
export IG_USE_CDP=1
```

### Port 9223 Sudah Dipakai

**Solusi:** Ganti port

```bash
# Launch Chrome dengan port lain
start "" chrome.exe --remote-debugging-port=9224 ...

# Set environment variable
export IG_CDP_URL="http://localhost:9224"
```

## Code Changes

### `modules/instagram_playwright.py`

1. **Constructor:** Tambah parameter `use_cdp` dan `cdp_url`
2. **launch_browser():** Coba CDP dulu, fallback ke launch baru
3. **close():** Jangan close browser jika CDP mode

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `IG_USE_CDP` | `0` (disabled) | Set `1` untuk enable CDP |
| `IG_CDP_URL` | `http://localhost:9223` | CDP endpoint URL |

## Best Practices

1. **Satu Chrome instance untuk satu bot** - jangan share CDP port
2. **Close context, bukan browser** - saat CDP mode aktif
3. **Check connection sebelum run** - `curl http://localhost:9223/json/version`
4. **Monitor Chrome memory** - CDP mode keep Chrome alive, bisa consume memory
5. **Restart Chrome setiap 24h** - untuk clear memory leak

## Performance

| Metric | Normal Mode | CDP Mode |
|--------|-------------|----------|
| Startup time | ~5-10s | ~1-2s |
| Memory | Fresh | Persistent |
| Instagram session | Fresh login | Reuse existing |
| Anti-bot risk | Higher | Lower |

## FAQ

**Q: Apakah CDP lebih aman dari bot detection?**  
A: Ya, karena pakai browser profile yang sudah dikenal Instagram (history, cookies, fingerprint).

**Q: Bisa pakai multiple profile?**  
A: Ya, launch Chrome dengan port berbeda per profile:
- Profile 10 → port 9223
- Profile 11 → port 9224

**Q: Apakah password tersimpan di bot?**  
A: Tidak. Bot hanya pakai cookies yang sudah ada di Chrome.

**Q: Chrome crash saat bot running, apa yang terjadi?**  
A: Bot akan error di next action. Restart Chrome dan bot.

## Resources

- Chrome DevTools Protocol: https://chromedevtools.github.io/devtools-protocol/
- Playwright CDP: https://playwright.dev/docs/api/class-browsertype#browser-type-connect-over-cdp
- Instagram automation skill: `~/hermes/skills/instagram-automation/SKILL.md`
