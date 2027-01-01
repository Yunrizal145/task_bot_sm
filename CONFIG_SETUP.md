# Config.json Setup Guide

## Overview
`config.json` menyimpan credentials untuk PR.Social dan Instagram (optional) agar tidak perlu input manual setiap kali run bot.

## Setup Steps

### 1. Copy Template
```bash
cp config.json.example config.json
```

### 2. Edit config.json
```json
{
  "pr_social": {
    "username": "your-email@example.com",
    "password": "your-password-here"
  },
  "instagram": {
    "username": "your-instagram-username",
    "password": "your-instagram-password"
  }
}
```

### 3. Fill Your Credentials

**PR.Social:**
- `username`: Email yang digunakan untuk login PR.Social
- `password`: Password akun PR.Social

**Instagram (optional):**
- Tidak digunakan saat ini (bot menggunakan existing Chrome session)
- Bisa diabaikan untuk sekarang

### 4. Security

⚠️ **PENTING:**
- `config.json` sudah ada di `.gitignore` (tidak akan ter-commit ke git)
- Jangan share file ini ke siapapun
- Jangan commit ke repository public

### 5. Verify

Run bot untuk test:
```bash
python run_pr_social_hybrid.py
```

Output yang diharapkan:
```
✅ Loaded credentials from config.json
   Email: you***example.com
```

## Troubleshooting

### Config not found
```
⚠️  config.json not found
📧 PR.Social Login Credentials:
Email: 
```

**Solution:** Buat `config.json` dari `config.json.example`

### Invalid JSON format
```
Error loading config: Expecting property name...
```

**Solution:** Check JSON syntax (trailing comma, quotes, brackets)

### Wrong credentials
```
❌ Login failed - captcha blocking
```

**Solution:** 
1. Verify credentials di `config.json`
2. Test login manual di browser
3. Bot akan race captcha, tapi kalau connection lambat bisa gagal

## File Structure

```
task_bot_sm/
├── config.json.example  (template)
├── config.json         (your actual credentials - GITIGNORED)
├── run_pr_social_hybrid.py
└── CONFIG_SETUP.md     (this file)
```

## Bot Behavior

- Jika `config.json` ada → auto-load credentials
- Jika `config.json` tidak ada → prompt manual input
- Credentials di config lebih aman karena tidak ketik manual (history shell)
