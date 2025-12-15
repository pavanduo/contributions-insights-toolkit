# Quick Start Guide

**Get your personal checklist running in 2 minutes**

---

## 🚀 Setup (First Time Only)

### Step 1: Generate Your Checklist

```bash
cd ~/Workspace/"PR Analysis 2025-26"/contributions-insights-toolkit

# Analyze your PRs (replace date with ~6 months ago)
toolkit init duolingo/duolingo-android \
  --period 26W \
  --user pavanduo:2024-06-09

# Generate personal checklist
toolkit checklist pavanduo
```

✅ Creates: `output/pavanduo_precommit_checklist.md`

---

### Step 2: Install the Hook

```bash
./install_private_hook.sh
```

✅ Installs to: `duolingo-android/.git/hooks/pre-commit` (invisible to others!)

---

## 📝 Daily Use

Just commit normally in `duolingo-android`:

```bash
cd ~/Workspace/Android/duolingo-android

# Your normal workflow
git add MyFile.kt
git commit -m "Add feature"

# Hook runs automatically, shows relevant checks
# Press 'y' to proceed, 'n' to review more
```

---

## 🔄 Update (Every 3-6 Months)

```bash
cd ~/Workspace/"PR Analysis 2025-26"/contributions-insights-toolkit

# Get fresh data
toolkit init duolingo/duolingo-android --period 26W --user pavanduo:2024-06-09
toolkit checklist pavanduo

# Deploy update
cp output/pavanduo_precommit_checklist.md ~/duolingo-checklists/
```

---

## 🗑️ Uninstall

```bash
cd ~/Workspace/"PR Analysis 2025-26"/contributions-insights-toolkit

./uninstall_private_hook.sh
```

✅ Safe removal with automatic backups

---

## ⚡ Commands Reference

| Task | Command |
|------|---------|
| Generate | `toolkit checklist pavanduo` |
| Install | `./install_private_hook.sh` |
| Update | `cp output/pavanduo_precommit_checklist.md ~/duolingo-checklists/` |
| Uninstall | `./uninstall_private_hook.sh` |
| Bypass (emergency) | `git commit --no-verify -m "msg"` |

---

## 🔒 Privacy

✅ **Completely invisible** - stored in `.git/hooks/` (never tracked)  
✅ **Local only** - checklist in `~/duolingo-checklists/`  
✅ **No traces** - teammates, CI/CD, GitHub can't see it

---

## 📚 Full Documentation

- **Complete Workflow:** `WORKFLOW_GUIDE.md` (detailed walkthrough)
- **Technical Details:** `PRIVATE_HOOK_GUIDE.md` (customization, troubleshooting)
- **Feature Overview:** `docs/guides/features.md`

---

**That's it! Start using your personal checklist now.** 🎉

