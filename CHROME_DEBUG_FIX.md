# Chrome Remote Debugging - Setup Guide (Windows)

## ⚠️ Chrome 136+ Critical Issue

Chrome 136+ **menolak** `--remote-debugging-port` jika menggunakan **default data directory**.

```
DevTools remote debugging requires a non-default data directory. Specify this using --user-data-dir.
```

**Artinya:** Command ini **TIDAK AKAN BEKERJA** di Chrome 136+:

```bash
# ❌ TIDAK BEKERJA di Chrome 136+
chrome.exe --remote-debugging-port=9223 --user-data-dir="C:\Users\ASUSVIVOBOOK14X\AppData\Local\Google\Chrome\User Data"
```

Alasan: `C:\Users\...\AppData\Local\Google\Chrome\User Data` adalah **default directory** Chrome, sehingga Chrome menolak debugging.

---

## ✅ Solusi: Dedicated Debug Profile

Buat folder terpisah (bukan default Chrome directory) yang berisi salinan Profile 10 Anda:

### Step 1: Kill Chrome

```bash
taskkill //F //IM chrome.exe 2>/dev/null
sleep 2
```

### Step 2: Copy Profile 10 ke folder debug

**PowerShell (RECOMMENDED):**
```powershell
$src = "$env:LOCALAPPDATA\Google\Chrome\User Data\Profile 10"
$dst = "$env:USERPROFILE\chrome-debug\Profile 10"
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\chrome-debug" | Out-Null
Copy-Item -Path $src -Destination $dst -Recurse -Force
Write-Host "Copied to $dst"
```

### Step 3: Launch Chrome dengan Debug Profile

**Git Bash (single line):**
```bash
"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9223 --user-data-dir="C:\Users\ASUSVIVOBOOK14X\chrome-debug" --profile-directory="Profile 10" --no-first-run --no-default-browser-check &
```

**PowerShell:**
```powershell
Start-Process "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" -ArgumentList @(
  "--remote-debugging-port=9223",
  "--user-data-dir=$env:USERPROFILE\chrome-debug",
  "--profile-directory=Profile 10",
  "--no-first-run",
  "--no-default-browser-check"
)
```

### Step 4: Verify

```bash
# Port listening?
netstat -ano | findstr :9223
# Expected: TCP  127.0.0.1:9223  0.0.0.0:0  LISTENING  <PID>

# CDP responding?
curl http://localhost:9223/json/version
# Expected: {"Browser":"Chrome/120...","webSocketDebuggerUrl":"ws://localhost:9223/..."}
```

### Step 5: Login Instagram (Sekali Saja)

Buka `https://instagram.com` di Chrome yang baru launch → login. Session tersimpan di `chrome-debug` profile.

---

## 🤖 Cara Pakai Bot (DYNAMIC DETECTION)

Bot sekarang **mendeteksi otomatis** Chrome instance yang running dengan remote debugging:

```bash
python run_pr_social_bot.py
```

**Menu Output:**
```
╔════════════════════════════════════════════╗
║          BROWSER CONNECTION MODE           ║
╚════════════════════════════════════════════╝

[*] Scanning for Chrome instances with remote debugging enabled...

╔════════════════════════════════════════════╗
║        ACTIVE CHROME INSTANCES             ║
╚════════════════════════════════════════════╝

  1. Port 9223 - Profile: Profile 10
  2. Port 9224 - Profile: Profile 11

╔════════════════════════════════════════════╗
║            FALLBACK OPTIONS                ║
╚════════════════════════════════════════════╝

  3. Launch new Chromium (fresh session)
  4. Manual port entry (advanced)

  0. Cancel

Enter choice: 1
```

### Cara Kerja Deteksi

1. **Scan ports** 9222-9229 via HTTP `/json/version`
2. **Baca process info** via `wmic` → extract `--remote-debugging-port`, `--user-data-dir`, `--profile-directory`
3. **Merge data** by port → tampilkan di menu
4. **User pilih** → bot connect ke selected port

---

## 🔍 Troubleshooting

### Port 9223 tidak LISTENING

| Cause | Fix |
|-------|-----|
| Chrome sudah running | `taskkill //F //IM chrome.exe` |
| `--user-data-dir` = default | Gunakan `~/chrome-debug` |
| Path Chrome salah | Cek `where.exe chrome.exe` |
| Port sudah dipakai | Ganti ke 9224 |

### Chrome minta "Allow remote debugging?" (144+)

Chrome 144+ approval flow. Solusi: gunakan dedicated profile (`~/chrome-debug`) yang otomatis bypass dialog ini.

### Cookies tidak terbawa

Copy ulang Profile 10 (Step 2). Pastikan file `Cookies` dan `Login Data` tercopy.

---

## 📝 Quick Commands

```bash
# Kill Chrome
taskkill //F //IM chrome.exe

# Launch (Git Bash - single line)
"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9223 --user-data-dir="C:\Users\ASUSVIVOBOOK14X\chrome-debug" --profile-directory="Profile 10" &

# Verify
netstat -ano | findstr :9223
curl http://localhost:9223/json/version

# Test detector
python utils/chrome_detector.py
```
