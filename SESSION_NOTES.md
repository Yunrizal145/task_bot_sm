# Task Bot SM - Session Notes

## Resume Key: "pr bot"

**Date:** 2026-12-30
**Project:** Task Bot SM - PR.Social Worker Bot
**Repository:** https://github.com/Yunrizal145/task_bot_sm
**Local Path (User):** `C:\Project AI Engineer\Bot Task SM PR\task_bot_sm`

---

## 📊 Project Status

### Latest Commits
- **41237d7**: Add task automation workflow (accounts + run commands)
- **41adddc**: Fix PR.Social Worker API integration (correct endpoints)
- **73023fd**: Initial API integration attempt (had wrong endpoints)

### Current Features
✅ License system (local machine ID validation)
✅ PR.Social Worker API client (correct endpoints)
✅ Account management (add, check limits, list)
✅ Task automation engine (simulation mode)
✅ Support 5 platforms: Instagram, TikTok, Twitter, YouTube, Telegram
✅ Batch workflow: fetch → execute → report
✅ Windows-compatible (ASCII-safe logging, cp1252 encoding)

---

## 🔧 Technical Details

### API Configuration
- **Base URL:** `https://api.pr.social/api/v1` (corrected)
- **Auth:** Query parameter `?api_token=prsa_xxx` (not Bearer header)
- **API Key Format:** `prsa_xxxxxxxxxxxxxxxxxxxx`
- **Get from:** https://pr.social/worker → API Keys

### Key Files
- `main.py` - CLI entry point, command handlers
- `utils/api_client.py` - PR.Social Worker API client (12 methods)
- `modules/task_executor.py` - Task execution engine (simulation mode)
- `utils/logger.py` - ASCII-safe logging for Windows
- `config.json` - Local API key storage (git-ignored)

### Commands
```
setup-api   - Setup API key
info        - Bot operator stats & available orders
tugas       - Services & orders list
wallet      - Wallet info & earning opportunities
accounts    - Manage linked accounts
run         - Run task automation (interactive)
```

### Workflow
1. `setup-api` → Configure API key
2. `accounts` → Add linked accounts (instagram, tiktok, etc)
3. `run` → Select platform → Select service → Execute batch

---

## 🚧 Pending Tasks

### 1. API Key Testing
**Status:** Waiting for user to share API key securely

**Secure Sharing Options:**
- Environment variable: `export PRSOCIAL_API_KEY="***"`
- Temporary file: `api_key_temp.txt` via private link
- Mock testing: Test flow without real API key

### 2. Real Platform Automation
**Status:** Current mode is SIMULATION only

**Next Steps:**
- Instagram: Implement with `instagrapi` library or Playwright
- TikTok: Browser automation or unofficial API
- Twitter: Use `tweepy` with Twitter API v2
- YouTube: YouTube Data API v3
- Telegram: `telethon` or `pyrogram`

**Requires:**
- Platform credentials (username/password or tokens)
- Rate limit handling
- Anti-bot detection (delays, human-like behavior)

### 3. Error Handling
- Retry logic for failed orders
- Handle account blocks/restrictions
- Graceful degradation on API errors

### 4. Persistence
- Save registered accounts to local file
- Task history/logs
- Earnings tracking

---

## 💡 Important Notes

### Windows Compatibility
- Python 3.13.7 on Windows 11 (Git Bash)
- Console encoding: cp1252 → Use ASCII-safe symbols
- Logging: `[OK][ERR][INFO][WARN]` instead of Unicode emojis
- File paths: Use Windows-style paths in user environment

### PR.Social Worker API Specifics
- Worker API for bot operators (not user API)
- Endpoints: `/services`, `/getOrders`, `/report`, `/accounts/add`
- Batch mode: Up to 200 orders per fetch, 500 reports per batch
- Rate limits: Account-based (hourly/daily limits)
- Instant earnings: Credited immediately after report

### Security
- API key stored in `config.json` (git-ignored)
- Never commit credentials
- Simulation mode for testing without real actions

---

## 📝 User Context

**User:** Hammad Yunrizal Aushaf (@Yunrizal145)
**Language:** Bahasa Indonesia (technical content in English)
**Preference:** Slow, careful execution with thorough review
**Machine ID:** A1A42064CA73E231

---

## 🎯 Next Session Goals

When user returns with key "pr bot":

1. **If API key provided:**
   - Test real API connection
   - Verify services/orders fetching
   - Test account linking
   - Run sample automation batch

2. **If no API key yet:**
   - Create mock API client for testing
   - Test full workflow with dummy data
   - Prepare documentation

3. **Implementation Priority:**
   - Instagram automation (most common platform)
   - Start with simple actions: like, follow
   - Add proper error handling
   - Implement rate limiting

---

## 🔗 Resources

- **PR.Social API Docs:** https://api.pr.social/docs/worker
- **Repository:** https://github.com/Yunrizal145/task_bot_sm
- **User Machine:** Windows 11, Git Bash, Python 3.13.7
- **Testing Environment:** Linux server (this session)

---

## 📌 Quick Resume

User built PR.Social Worker bot for Windows. API integration fixed (correct endpoints). Task automation workflow complete (simulation mode). Waiting for API key to test real execution. Next: Real platform automation implementation (Instagram first).

---

**Last Updated:** 2026-12-30T20:21:15Z
**Session Status:** Paused - Resume with "pr bot"
