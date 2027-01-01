# Setup Chrome & Check Port - Quick Reference

## 🚀 Quick Start (Git Bash)

### 1. Run setup script
```bash
bash setup_chrome.sh
```

Script akan:
- Kill Chrome existing
- Launch Chrome dengan `--remote-debugging-port=9223`
- Check port 9223 sudah listening
- Display instruksi selanjutnya

---

## 📋 Manual Commands (Alternative)

### Option A: Kill Chrome + Launch dengan port 9223
```bash
# Kill Chrome
taskkill //F //IM chrome.exe

# Launch Chrome dengan debug port
"/c/Program Files (x86)/Google/Chrome/Application/chrome.exe" \
  --remote-debugging-port=9223 \
  --user-data-dir="$HOME/chrome-debug" &
```

### Option B: Launch tanpa kill (jika Chrome belum jalan)
```bash
# Langsung launch
"/c/Program Files (x86)/Google/Chrome/Application/chrome.exe" \
  --remote-debugging-port=9223 \
  --user-data-dir="$HOME/chrome-debug" &
```

---

## 🔍 Check Port 9223

### Method 1: netstat (Git Bash)
```bash
netstat -ano | grep 9223
```

**Output kalau success:**
```
TCP    0.0.0.0:9223           0.0.0.0:0              LISTENING       12345
TCP    [::]:9223              [::]:0                 LISTENING       12345
```

### Method 2: PowerShell
```powershell
netstat -ano | Select-String "9223"
```

### Method 3: Test connection
```bash
curl http://localhost:9223/json/version
```

**Output kalau success:**
```json
{
   "Browser": "Chrome/120.0.6099.109",
   "Protocol-Version": "1.3",
   "User-Agent": "Mozilla/5.0...",
   "V8-Version": "12.0.267.8",
   "WebKit-Version": "537.36"
}
```

---

## ⚠️ Troubleshooting

### Port 9223 tidak listening?

**Kemungkinan 1:** Chrome belum fully loaded
```bash
# Tunggu 5 detik, check lagi
sleep 5
netstat -ano | grep 9223
```

**Kemungkinan 2:** Port sudah digunakan process lain
```bash
# Check process yang pakai port 9223
netstat -ano | grep 9223

# Output example:
# TCP    0.0.0.0:9223    0.0.0.0:0    LISTENING    8472

# Kill process by PID (8472)
taskkill //F //PID 8472
```

**Kemungkinan 3:** Chrome path salah
```bash
# Check Chrome location
ls "/c/Program Files/Google/Chrome/Application/chrome.exe"
ls "/c/Program Files (x86)/Google/Chrome/Application/chrome.exe"

# Gunakan path yang benar
```

---

## ✅ Verification Checklist

Before running bot, verify:

- [ ] Chrome terbuka (window visible)
- [ ] Port 9223 listening (`netstat -ano | grep 9223`)
- [ ] Instagram logged in (instagram.com di tab 1)
- [ ] PR.Social logged in (pr.social/dashboard di tab 2)
- [ ] Kedua tab aktif dan loaded

Kalau semua ✅, run:
```bash
python run_instagram_auto.py
```

---

## 🔄 Restart Chrome

Kalau perlu restart Chrome (reset session):
```bash
# Kill Chrome
taskkill //F //IM chrome.exe

# Clear debug profile (optional)
rm -rf "$HOME/chrome-debug"

# Launch ulang
bash setup_chrome.sh
```

---

## 📝 Notes

- `--user-data-dir="$HOME/chrome-debug"` → Isolated profile (tidak ganggu Chrome normal)
- Port 9223 → Default port untuk bot ini (bisa diganti di code kalau perlu)
- Chrome harus tetap berjalan selama bot running
- Jangan minimize Chrome (pywinauto perlu window visible)
