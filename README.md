# Task Bot SM (Social Media)

**Versi Windows & Linux** — Multi-platform CLI toolkit untuk manajemen tugas sosial media berbasis Python.

[![Python](https://img.shields.io/badge/Python-3.13%2B-blue.svg)](https://www.python.org/)

## 🚀 Fitur

- **Interactive CLI Dashboard** dengan Rich & Prompt Toolkit
- **Multi-Platform Support**: Instagram, TikTok, GitHub, Twitter/X
- **Account Manager**: Kelola beberapa akun sekaligus
- **Task Overview**: Monitor dan eksekusi tugas otomatis
- **Wallet Management**: Tracking saldo & riwayat
- **License System**: Validasi berbasis Machine ID
- **Cross-Platform**: Windows, Linux, macOS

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

### Jalankan Bot

```bash
python main.py
```

### License Activation

Saat pertama kali dijalankan, masukkan license key:

- **Demo Mode**: Ketik `demo`
- **Licensed**: Masukkan key format `PRSOCIAL-XXXXX`

### Perintah CLI

| Perintah           | Fungsi                         |
| ------------------ | ------------------------------ |
| `help`             | Menampilkan daftar perintah    |
| `info`             | Informasi akun aktif           |
| `tugas`            | Ringkasan dan manajemen tugas  |
| `wallet`           | Status saldo dan wallet        |
| `license`          | Lihat status lisensi perangkat |
| `ig [action]`      | Jalankan modul Instagram       |
| `tiktok [action]`  | Jalankan modul TikTok          |
| `github [action]`  | Jalankan modul GitHub          |
| `twitter [action]` | Jalankan modul Twitter/X       |
| `exit`             | Keluar dari aplikasi           |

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
