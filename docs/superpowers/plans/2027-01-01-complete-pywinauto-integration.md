# Complete pywinauto Integration for PR.Social Microtask Bot - Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Complete pywinauto integration for all 3 Instagram microtask types (Follow, Like, Comment) in PR.Social bot, plus cleanup unused files and improve logging.

**Architecture:** Hybrid Playwright (dashboard navigation) + pywinauto (Instagram actions) approach. Dashboard operations use Playwright, Instagram actions use pywinauto to bypass CDP detection.

**Tech Stack:** Python 3.11+, Playwright, pywinauto, pywin32, Windows UI Automation API

**Spec:** INTEGRATION_STATUS.md, requirements documented in conversation

## Global Constraints

- Windows-only for pywinauto backend (fallback to Playwright on other platforms)
- Chrome must be running with active Instagram session for pywinauto
- All 3 Instagram task types must be supported: Follow, Like, Comment
- Preserve existing Playwright code paths as fallback
- Maintain backward compatibility with existing bot workflow
- No breaking changes to dashboard navigation

## Review Focus

- Comment action clipboard handling may fail if clipboard access is denied → Test with empty clipboard
- Instagram UI changes may break keyboard shortcuts (C for comment, L for like) → Test fallback to element clicking
- Screenshot upload may fail if file size exceeds limit → Validate file size before upload
- pywinauto connection may fail if Chrome minimized → Validate window visibility before actions
- Rate limiting may trigger Instagram blocks → Implement delays between actions

---

## Task 1: Complete Like Action with pywinauto Integration

**Files:**
- Modify: `pr_social_task_bot.py:603-670` (perform_like_action method)

**Interfaces:**
- Consumes: `self.automation_backend` (str), `self._get_pywinauto_instance()` (method)
- Produces: `_perform_like_pywinauto(post_url: str) -> bool`, `_perform_like_playwright(post_url: str) -> bool`

- [ ] **Step 1: Backup original method**

```bash
cp pr_social_task_bot.py pr_social_task_bot.py.backup
```

- [ ] **Step 2: Replace perform_like_action method with routing logic**

Update `perform_like_action` at line 603 to:
1. Extract Instagram post URL from dashboard (`/p/` in URL for post detection)
2. Check `self.automation_backend` value
3. Route to `_perform_like_pywinauto()` if 'pywinauto', else `_perform_like_playwright()`

- [ ] **Step 3: Implement `_perform_like_pywinauto(post_url: str) -> bool`**

```python
async def _perform_like_pywinauto(self, post_url: str) -> bool:
    ig = self._get_pywinauto_instance()
    if not ig:
        return await self._perform_like_playwright(post_url)
    
    ig.navigate_to_url(post_url, wait_load=3)
    success = ig.like_post(post_url)
    
    if success:
        self.logger.info("✅ Successfully liked post")
        return True
    else:
        self.logger.warning("⚠️ Like button not found or already liked")
        return False
```

- [ ] **Step 4: Rename original perform_like_action body to `_perform_like_playwright`**

Move existing Playwright logic (lines 606-669) to new method `_perform_like_playwright(post_url: str) -> bool`

- [ ] **Step 5: Test Like action with pywinauto**

Run bot, claim Like task from PR.Social dashboard, verify:
- URL extraction works
- pywinauto backend selected on Windows
- Like action executes successfully
- Returns to dashboard for verification

Expected: Task completed without Instagram detection

- [ ] **Step 6: Commit**

```bash
git add pr_social_task_bot.py
git commit -m "feat: complete Like action with pywinauto integration

- Add _perform_like_pywinauto() method
- Route Like action based on automation_backend
- Extract post URL from dashboard
- Fallback to Playwright if pywinauto unavailable"
```

---

## Task 2: Complete Comment Action with pywinauto Integration

**Files:**
- Modify: `pr_social_task_bot.py:671-762` (perform_comment_action method)

**Interfaces:**
- Consumes: `self.automation_backend` (str), `self._get_pywinauto_instance()` (method), `self.screenshot_path` (str)
- Produces: `_perform_comment_pywinauto(post_url: str) -> bool`, `_perform_comment_playwright(post_url: str) -> bool`

- [ ] **Step 1: Update perform_comment_action method with routing logic**

Update `perform_comment_action` at line 671 to:
1. Copy comment text via "Salin Komentar" button (Playwright - dashboard operation)
2. Extract Instagram post URL from dashboard
3. Check `self.automation_backend` value
4. Route to `_perform_comment_pywinauto()` if 'pywinauto', else `_perform_comment_playwright()`

- [ ] **Step 2: Implement `_perform_comment_pywinauto(post_url: str) -> bool`**

```python
async def _perform_comment_pywinauto(self, post_url: str) -> bool:
    ig = self._get_pywinauto_instance()
    if not ig:
        return await self._perform_comment_playwright(post_url)
    
    ig.navigate_to_url(post_url, wait_load=3)
    
    # Comment text already in clipboard, paste via keyboard
    ig.chrome_window.set_focus()
    from pywinauto.keyboard import send_keys
    send_keys("c")  # Open comment field
    await asyncio.sleep(0.5)
    send_keys("^v")  # Paste
    await asyncio.sleep(0.5)
    send_keys("^{ENTER}")  # Submit
    await asyncio.sleep(2)
    
    # Take screenshot
    self.screenshot_path = f"screenshots/comment_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    ig.take_screenshot(self.screenshot_path)
    
    self.logger.info("✅ Comment posted successfully")
    return True
```

- [ ] **Step 3: Rename original comment logic to `_perform_comment_playwright`**

Move existing Playwright comment logic to `_perform_comment_playwright(post_url: str) -> bool`

- [ ] **Step 4: Test Comment action with pywinauto**

Run bot, claim Comment task, verify:
- Comment copied from dashboard
- Post URL extracted
- pywinauto posts comment successfully
- Screenshot captured
- Dashboard receives screenshot for verification

Expected: Comment posted without detection, screenshot uploaded

- [ ] **Step 5: Commit**

```bash
git add pr_social_task_bot.py
git commit -m "feat: complete Comment action with pywinauto integration

- Add _perform_comment_pywinauto() method with clipboard handling
- Implement keyboard shortcuts (C for comment, Ctrl+V paste, Ctrl+Enter submit)
- Take screenshot after comment posted
- Route based on automation_backend with Playwright fallback"
```

---

## Task 3: Cleanup Unused Files and Archive Old Documentation

**Files:**
- Delete: `main.py`, `modules/multi_platform_automation.py`, `modules/task_executor.py`, `utils/api_client.py`, `utils/license_check.py`
- Archive: `CDP_SETUP_OLD.md`, `CHROME_DEBUG_FIX.md`, `SESSION_NOTES.md` → `archive/`

**Interfaces:**
- Consumes: None
- Produces: Cleaner project structure

- [ ] **Step 1: Verify files are unused**

```bash
grep -r "from main\|import main\|from modules.multi_platform\|from modules.task_executor\|from utils.api_client\|from utils.license_check" --include="*.py" | grep -v "main.py"
```

Expected: No references found (except self-references in deleted files)

- [ ] **Step 2: Archive old documentation**

```bash
mkdir -p archive
mv CDP_SETUP_OLD.md CHROME_DEBUG_FIX.md SESSION_NOTES.md archive/
```

- [ ] **Step 3: Delete unused Python modules**

```bash
rm main.py
rm modules/multi_platform_automation.py modules/task_executor.py
rm utils/api_client.py utils/license_check.py
```

- [ ] **Step 4: Update .gitignore**

Add to `.gitignore`:
```
archive/
*.backup
pr_social_task_bot_updated.py
```

- [ ] **Step 5: Commit cleanup**

```bash
git add -A
git commit -m "chore: cleanup unused files and archive old docs

- Remove unused modules (main.py, multi_platform, task_executor, api_client, license_check)
- Archive old documentation (CDP_SETUP_OLD, CHROME_DEBUG_FIX, SESSION_NOTES)
- Update .gitignore for archive and backup files"
```

---

## Task 4: Improve Logging and Add Session Summary

**Files:**
- Modify: `pr_social_task_bot.py:792-882` (task_loop and cleanup methods)

**Interfaces:**
- Consumes: `self.task_count` (int), `self.start_time` (datetime), `self.automation_backend` (str)
- Produces: Enhanced logging with success/fail tracking, session summary

- [ ] **Step 1: Add success/fail counters to __init__**

Add to `__init__` method:
```python
self.success_count = 0
self.fail_count = 0
self.follow_count = 0
self.like_count = 0
self.comment_count = 0
```

- [ ] **Step 2: Update task_loop to track success/fail**

In `task_loop` method, after each action:
```python
if success:
    self.success_count += 1
    if self.current_task_type == "follow":
        self.follow_count += 1
    elif self.current_task_type == "like":
        self.like_count += 1
    elif self.current_task_type == "comment":
        self.comment_count += 1
else:
    self.fail_count += 1
```

- [ ] **Step 3: Add session summary method**

```python
def print_session_summary(self):
    duration = datetime.now() - self.start_time if self.start_time else timedelta(0)
    
    self.logger.info("\n" + "=" * 70)
    self.logger.info("SESSION SUMMARY")
    self.logger.info("=" * 70)
    self.logger.info(f"Platform: {self.platform}")
    self.logger.info(f"Automation Backend: {self.automation_backend}")
    self.logger.info(f"Total Tasks: {self.task_count}")
    self.logger.info(f"  ✅ Success: {self.success_count}")
    self.logger.info(f"  ❌ Failed: {self.fail_count}")
    self.logger.info(f"Task Breakdown:")
    self.logger.info(f"  Follow: {self.follow_count}")
    self.logger.info(f"  Like: {self.like_count}")
    self.logger.info(f"  Comment: {self.comment_count}")
    self.logger.info(f"Duration: {duration}")
    self.logger.info(f"Success Rate: {self.success_count / self.task_count * 100:.1f}%" if self.task_count > 0 else "N/A")
    self.logger.info("=" * 70)
```

- [ ] **Step 4: Call summary in cleanup method**

Add to `cleanup()` method before closing browser:
```python
self.print_session_summary()
```

- [ ] **Step 5: Test logging improvements**

Run bot for 5-10 tasks, verify:
- Success/fail tracked correctly
- Task type counters increment
- Session summary displays at end
- All metrics accurate

Expected: Clear session summary with breakdown

- [ ] **Step 6: Commit logging improvements**

```bash
git add pr_social_task_bot.py
git commit -m "feat: improve logging with session summary and metrics

- Add success/fail/type counters
- Track Follow/Like/Comment breakdown
- Print session summary on cleanup
- Show success rate and duration"
```

---

## Task 5: Update Documentation and Create Unified README

**Files:**
- Modify: `README.md`
- Create: `docs/PYWINAUTO_COMPLETE_GUIDE.md`
- Update: `INTEGRATION_STATUS.md`

**Interfaces:**
- Consumes: Implementation from Tasks 1-4
- Produces: Complete documentation for end users

- [ ] **Step 1: Update INTEGRATION_STATUS.md**

Change status from:
```
✅ Follow action: integrated
⏳ Like action: TODO
⏳ Comment action: TODO
```

To:
```
✅ Follow action: Complete
✅ Like action: Complete
✅ Comment action: Complete
✅ All 3 Instagram microtask types fully integrated
```

- [ ] **Step 2: Create unified guide**

Create `docs/PYWINAUTO_COMPLETE_GUIDE.md` combining:
- Quick start (from QUICK_START.md)
- Setup instructions (from PYWINAUTO_SETUP.md)
- Integration guide (from INTEGRATION_GUIDE.md)
- All 3 task types documented with examples

- [ ] **Step 3: Update main README.md**

Update README.md with:
1. Feature list (all 3 task types with pywinauto)
2. Quick start commands
3. Link to PYWINAUTO_COMPLETE_GUIDE.md
4. Status badges (✅ Production ready)

- [ ] **Step 4: Commit documentation**

```bash
git add README.md docs/PYWINAUTO_COMPLETE_GUIDE.md INTEGRATION_STATUS.md
git commit -m "docs: update documentation for complete pywinauto integration

- Update README with all features
- Create unified pywinauto guide
- Mark integration status as complete
- Add usage examples for all 3 task types"
```

---

## Execution Plan

**Recommended approach:** Native execution (I implement all tasks in this session)

**Rationale:** Tasks are sequential and tightly coupled (each depends on previous task's code). Native execution faster for linear dependency chain. Single reviewer at end more efficient than per-task reviews.

Plan complete and ready for execution. Does this plan capture what you want, and should I proceed with native execution?
