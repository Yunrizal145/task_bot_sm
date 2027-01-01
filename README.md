# Task Bot SM (Social Media)

**Versi Windows & Linux** — Multi-platform CLI toolkit untuk manajemen tugas sosial media berbasis Python.

[![Python](https://img.shields.io/badge/Python-3.13%2B-blue.svg)](https://www.python.org/)

## 🚀 Fitur

- ✅ **PR.Social Dashboard Automation** — Full integration dengan Playwright + pywinauto
- ✅ **Instagram Automation (3 Task Types)**:
  - Follow users (bypass CDP detection)
  - Like posts (bypass CDP detection)
  - Comment on posts with screenshots (bypass CDP detection)
- ✅ **Standalone Bot** — Interactive CLI untuk Instagram automation
- ✅ **Session Logging & Metrics** — Track success rate, task breakdown, duration
- ✅ **Cross-Platform**: Windows (primary), Linux/macOS support
- ✅ **Rate Limiting** — Built-in delays to avoid Instagram blocks

## 📦 Instalasi

### 1. Clone Repository

```bash
git clone https://github.com/Yunrizal145/task_bot_sm.git
cd task_bot_sm
```

### 2. Setup Virtual Environment

**Windows (Git Bash / PowerShell):**

```bash
python -m venv venv
source venv/Scripts/activate  # Git Bash
# atau
.\venv\Scripts\Activate.ps1   # PowerShell
```

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## 🎮 Cara Menggunakan

### Option 1: PR.Social Dashboard Bot (Fully Automated)

```bash
python run_pr_social_bot.py
```

**Features:**
- Auto-claim microtasks dari PR.Social dashboard
- Support 3 Instagram task types: Follow, Like, Comment
- Automatic verification setelah task complete
- Session summary dengan metrics lengkap

### Option 2: Standalone Instagram Bot (Interactive)

```bash
python run_instagram_pywinauto.py
```

**Features:**
- Interactive menu untuk pilih action (Follow, Like, Comment, DM)
- Built-in rate limiting
- No dashboard dependency
- Manual input URLs/usernames

---

## 📚 Documentation

- **Integration Status**: [INTEGRATION_STATUS.md](INTEGRATION_STATUS.md) — Implementation details
- **Quick Start Guide**: [QUICK_START.md](QUICK_START.md) — Setup dan usage
- **Setup Guide**: [PYWINAUTO_SETUP.md](PYWINAUTO_SETUP.md) — pywinauto configuration
- **Integration Guide**: [INTEGRATION_GUIDE.md](INTEGRATION_GUIDE.md) — Code examples

---

## ✅ Status

**Production Ready** — All 3 Instagram task types fully integrated with pywinauto (bypass CDP detection)

## 🛠️ Struktur Project

```
task_bot_sm/
│
├── main.py              # Entry point utama & CLI
├── requirements.txt     # Dependencies
├── config.json          # Konfigurasi (auto-generated)
├── license.key          # File lisensi lokal (auto-generated)
│
├── modules/             # Modul platform sosial
│   ├── __init__.py
│   ├── instagram.py
│   ├── tiktok.py
│   ├── github_mod.py
│   └── twitter.py
│
└── utils/               # Utilitas pendukung
    ├── __init__.py
    ├── logger.py
    └── license_check.py
```

## 🔐 Security & Disclaimer

- Gunakan hanya untuk akun yang Anda miliki sendiri
- Patuhi Terms of Service dari setiap platform
- Jangan commit file sensitif (`config.json`, `license.key`) ke repository
- Project ini untuk keperluan edukasi dan automasi personal

## 📄 License

HY License - Copyright © 2026 Hammad Yunrizal Aushaf

## 🤝 Contributing

Pull requests welcome! Untuk perubahan besar, silakan buka issue terlebih dahulu.

## 📧 Contact

- GitHub: [@Yunrizal145](https://github.com/Yunrizal145)
- Project: [task_bot_sm](https://github.com/Yunrizal145/task_bot_sm)

---

**Built with Python 3.13 | Rich | Prompt Toolkit**
