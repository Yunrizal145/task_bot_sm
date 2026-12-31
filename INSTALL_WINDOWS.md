# Instalasi Playwright + Chromium di Windows

## Check Instalasi Existing

### 1. Check Python Virtual Environment
```bash
# Di Git Bash, masuk ke direktori project
cd "C:/Project AI Engineer/Bot Task SM PR/task_bot_sm"

# Check apakah venv ada
ls venv/

# Activate venv
source venv/Scripts/activate
```

### 2. Check Playwright Installed
```bash
# Check apakah playwright terinstall
python -c "import playwright; print('Playwright version:', playwright.__version__)"

# Jika error "No module named 'playwright'", lanjut ke instalasi
```

### 3. Check Chromium Browser Downloaded
```bash
# Check browser yang sudah di-download
python -m playwright install --dry-run

# Atau check langsung di folder
ls ~/.cache/ms-playwright/chromium*/
```

---

## 📦 Instalasi Dependencies (Jika Belum Ada)

### Step 1: Install Python Packages
```bash
# Pastikan venv aktif
source venv/Scripts/activate

# Install playwright dan instagrapi
pip install playwright instagrapi

# Verify installation
pip list | grep -E "playwright|instagrapi"
```

### Step 2: Download Chromium Browser
```bash
# Download Chromium (sekitar 150MB)
python -m playwright install chromium

# Atau download semua browser (chromium, firefox, webkit)
python -m playwright install
```

### Step 3: Verify Installation
```bash
# Test import
python -c "from playwright.sync_api import sync_playwright; print('Playwright OK')"
python -c "from instagrapi import Client; print('Instagrapi OK')"

# Check browser location
python -m playwright install --dry-run
```

---

## 🔧 Troubleshooting Windows

### Error: "playwright: command not found"
```bash
# Gunakan python -m playwright instead
python -m playwright install chromium
```

### Error: Permission Denied
```bash
# Run Git Bash as Administrator
# Atau install di user directory (default)
```

### Error: SSL Certificate
```bash
# Update pip first
python -m pip install --upgrade pip

# Retry installation
pip install playwright instagrapi --trusted-host pypi.org --trusted-host files.pythonhosted.org
```

---

## 🎯 Quick Install (All-in-One)

```bash
# Jalankan semua sekaligus
cd "C:/Project AI Engineer/Bot Task SM PR/task_bot_sm"
source venv/Scripts/activate
pip install --upgrade pip
pip install playwright instagrapi
python -m playwright install chromium
python -c "from playwright.sync_api import sync_playwright; from instagrapi import Client; print('✓ Installation Complete')"
```

---

## 📱 Instagram 2FA Tanpa Email

Karena Instagram Anda hanya terkoneksi ke **nomor telepon**, ada 3 opsi:

### Opsi 1: SMS Verification Code
```bash
# Jalankan script
python modules/instagram_instagrapi.py

# Instagram akan kirim SMS ke nomor: 6285385411806
# Masukkan kode 6 digit dari SMS
```

### Opsi 2: Approval via Instagram App (Sudah Dilakukan)
Jika sudah approve dari app tapi masih minta code, berarti:
- Approval hanya untuk "recognize device"
- Masih perlu SMS code untuk login programmatic

### Opsi 3: Skip 2FA untuk Testing (Gunakan API Simulation)
```bash
# Jalankan bot tanpa Instagram real
python test_full_workflow.py

# Atau gunakan mode simulation di main.py
python main.py run --simulation
```

---

## ⚠️ Catatan Penting

1. **Windows Path**: Gunakan forward slash `/` atau escape backslash `\\`
2. **Git Bash**: Command Linux-style work di Git Bash
3. **Admin Rights**: Beberapa install butuh administrator
4. **Chromium Size**: ~150MB download, pastikan koneksi stabil
5. **Instagram SMS**: Pastikan nomor aktif bisa terima SMS

---

## 🧪 Test Installation

```bash
# Test 1: Playwright
python -c "from playwright.sync_api import sync_playwright; print('✓ Playwright OK')"

# Test 2: Instagrapi
python -c "from instagrapi import Client; print('✓ Instagrapi OK')"

# Test 3: Chromium
python -c "from playwright.sync_api import sync_playwright; p = sync_playwright().start(); b = p.chromium.launch(); print('✓ Chromium OK'); b.close(); p.stop()"

# Test 4: Full Workflow (No Instagram login)
python test_full_workflow.py
```

---

## 📞 Untuk Instagram dengan Nomor Telepon

Ketika menjalankan `instagram_instagrapi.py`, Anda akan diminta:

```
Enter code (6 digits) for 6285385411806 (ChallengeChoice.SMS): _
```

**Langkah:**
1. Run script: `python modules/instagram_instagrapi.py`
2. Script akan trigger SMS ke nomor: **6285385411806**
3. Check SMS inbox di HP
4. Masukkan 6 digit code
5. Login berhasil, session tersimpan

**Session File:** `instagram_session_6285385411806.json`
- Login pertama butuh SMS code
- Login berikutnya otomatis (pakai session)

---

## 🎉 Ready to Run

Setelah instalasi selesai:

```bash
# Test Instagram login (akan kirim SMS)
python modules/instagram_instagrapi.py

# Atau test workflow lengkap
python test_full_workflow.py

# Run bot simulation
python main.py run
```
