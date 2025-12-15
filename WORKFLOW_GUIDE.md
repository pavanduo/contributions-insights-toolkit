# Complete Workflow Guide

**From generating your checklist to using it daily**

---

## 📋 Table of Contents

1. [Generate Checklist](#1-generate-checklist)
2. [Install Hook](#2-install-hook)
3. [Use It Daily](#3-use-it-daily)
4. [Update Checklist](#4-update-checklist)
5. [Uninstall Hook](#5-uninstall-hook)

---

## 1️⃣ Generate Checklist

### First Time Setup

**Step 1:** Analyze your GitHub PRs and code reviews

```bash
cd ~/Workspace/"PR Analysis 2025-26"/contributions-insights-toolkit

# Run full analysis
toolkit init duolingo/duolingo-android \
  --period 26W \
  --user pavanduo:2024-06-09
```

**What this does:**
- Fetches all your PRs from the last 26 weeks
- Extracts ALL code review comments you received
- Filters out bots, AI reviewers, automated patterns
- Analyzes patterns and categorizes feedback

**Output:** Several files in `output/` directory

---

**Step 2:** Generate your personal checklist

```bash
toolkit checklist pavanduo
```

**What this does:**
- Reads your analyzed code review data
- Extracts recurring patterns and themes
- Groups feedback into actionable categories
- Generates checklist with frequency counts

**Output:** `output/pavanduo_precommit_checklist.md`

**Contents:**
```markdown
# Android Pre-Commit Checklist
**Engineer:** pavanduo | **Based on:** 674 code review comments

## Testing Principles (7 rules)
☑️ Use real/fake objects instead of mocks
   Seen 2× in your past reviews

## Experiment Best Practices (5 rules)  
☑️ Call getConditionAndTreat() AFTER eligibility checks
   Seen 8× in your past reviews ⚠️ Your #1 issue!

## RxJava & Reactive Patterns (4 rules)
☑️ Add unsubscribeOnCleared() for subscriptions
   Seen 1× in your past reviews
...
```

---

## 2️⃣ Install Hook

### One Command

```bash
cd ~/Workspace/"PR Analysis 2025-26"/contributions-insights-toolkit

./install_private_hook.sh
```

### What Happens

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔒 Installing Private Pre-Commit Hook
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📁 Creating private checklist directory...
   ✅ Created: ~/duolingo-checklists/

📋 Copying your personal checklist...
   ✅ Checklist copied to: ~/duolingo-checklists/pavanduo_precommit_checklist.md

🪝 Installing pre-commit hook...
   ✅ Hook installed at: ~/Workspace/Android/duolingo-android/.git/hooks/pre-commit

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ INSTALLATION COMPLETE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📍 Your checklist: ~/duolingo-checklists/pavanduo_precommit_checklist.md
🪝 Hook location: ~/Workspace/Android/duolingo-android/.git/hooks/pre-commit

🔒 PRIVACY GUARANTEED:
   ✅ Hook lives in .git/hooks/ (NEVER tracked by git)
   ✅ Checklist stored outside repo
   ✅ No .gitignore entry needed
   ✅ Nobody knows you're using it
```

### What Got Installed

| Component | Location | Purpose |
|-----------|----------|---------|
| **Checklist** | `~/duolingo-checklists/pavanduo_precommit_checklist.md` | Your personal rules |
| **Hook Script** | `~/Workspace/Android/duolingo-android/.git/hooks/pre-commit` | Runs on commit |

### Files Structure

```
~/duolingo-checklists/
└── pavanduo_precommit_checklist.md    ← Your rules (outside repo)

~/Workspace/Android/duolingo-android/
└── .git/
    └── hooks/
        └── pre-commit                  ← Runs automatically (never tracked)
```

**Key Point:** Both files are OUTSIDE git tracking. Completely invisible to others!

---

## 3️⃣ Use It Daily

### Normal Workflow

You work as usual in `duolingo-android`:

```bash
cd ~/Workspace/Android/duolingo-android

# Make changes to experiment code
vim app/src/main/kotlin/com/duolingo/ExperimentFeature.kt

# Stage your changes
git add app/src/main/kotlin/com/duolingo/ExperimentFeature.kt

# Commit as normal
git commit -m "Add new experiment feature"
```

### Hook Activates Automatically

**The hook detects** you're changing experiment code and shows:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
## Experiment Best Practices
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

☑️ Call getConditionAndTreat() AFTER eligibility checks to prevent overtreatment
   **Seen 8× in your past reviews** ⚠️

   Example from past review:
   "Is there any situation where the country might be India but the UI 
   language isn't English? If so, I think it would result in overtreatment..."

☑️ Pass TreatmentRecord as parameter, don't fetch inside methods
   **Seen 2× in your past reviews**

☑️ Use client-side experiments for logged-out users, not hardcoded CONTROL
   **Seen 1× in your past reviews**

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 PERSONAL PRE-COMMIT CHECKLIST
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Based on YOUR past code review patterns.

Did you review the relevant items above? (y/n)
```

### Your Choices

**Press `y`** → Commit proceeds
```bash
y
✅ Checklist reviewed. Proceeding with commit...

[branch-name abc1234] Add new experiment feature
 1 file changed, 45 insertions(+)
```

**Press `n`** → Commit blocked
```bash
n
❌ Commit aborted. Please review the checklist and try again.
```

Then fix issues and try again.

### Smart Detection

Hook only shows **relevant** sections:

| You're Committing | Hook Shows |
|-------------------|------------|
| `ExperimentFeature.kt` | Experiment Best Practices ✅ |
| `MyFeatureTest.kt` | Testing Principles ✅ |
| `RxViewModel.kt` | RxJava & Reactive Patterns ✅ |
| `CustomView.kt` + `.xml` | UI/UX Best Practices ✅ |
| `DataClass.kt` | Kotlin Idioms ✅ |
| `README.md` | Nothing (silent) ✅ |

**No spam!** Only shows what's relevant to your changes.

---

## 4️⃣ Update Checklist

### When to Update

Update your checklist when:
- ✅ You get new code review feedback
- ✅ 3-6 months have passed
- ✅ You switched teams/projects
- ✅ New patterns emerge

### Update Workflow

**Step 1:** Re-analyze with fresh data

```bash
cd ~/Workspace/"PR Analysis 2025-26"/contributions-insights-toolkit

# Analyze last 26 weeks (gets latest reviews)
toolkit init duolingo/duolingo-android \
  --period 26W \
  --user pavanduo:2024-06-09
```

**Step 2:** Regenerate checklist

```bash
toolkit checklist pavanduo
```

This overwrites `output/pavanduo_precommit_checklist.md` with fresh data.

**Step 3:** Deploy updated checklist

```bash
# Copy new version to active location
cp output/pavanduo_precommit_checklist.md ~/duolingo-checklists/
```

**That's it!** Next commit will use the updated checklist.

### Verify Update

```bash
# Check modification time
ls -lh ~/duolingo-checklists/pavanduo_precommit_checklist.md

# Preview content
head -30 ~/duolingo-checklists/pavanduo_precommit_checklist.md
```

### Update Strategy

**Recommended:** Update every **3-6 months**

Why?
- Patterns change as you improve
- New team practices emerge
- Old feedback becomes less relevant

**Quick Check:** If your #1 issue (e.g., overtreatment) drops from 8× to 0×, you've internalized it! 🎉

---

## 5️⃣ Uninstall Hook

### Safe Uninstall

```bash
cd ~/Workspace/"PR Analysis 2025-26"/contributions-insights-toolkit

./uninstall_private_hook.sh
```

### What Happens

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🗑️  Uninstalling Private Pre-Commit Hook
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Found installed components:
  ✅ Pre-commit hook: ~/Workspace/Android/duolingo-android/.git/hooks/pre-commit
  ✅ Checklist: ~/duolingo-checklists/pavanduo_precommit_checklist.md

Proceed with uninstall? (y/n) y

📦 Backing up hook to: ~/.duolingo-hook-backups/pre-commit.20241215_161900
🗑️  Removing hook: .git/hooks/pre-commit
   ✅ Hook removed

📦 Backing up checklist to: ~/.duolingo-hook-backups/pavanduo_precommit_checklist.20241215_161900.md
🗑️  Removing checklist: ~/duolingo-checklists/pavanduo_precommit_checklist.md
   ✅ Checklist removed

🗑️  Removing empty directory: ~/duolingo-checklists
   ✅ Directory removed

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ UNINSTALL COMPLETE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📦 Backups saved to: ~/.duolingo-hook-backups/

To restore later:
  cp ~/.duolingo-hook-backups/pre-commit.20241215_161900 \
     ~/Workspace/Android/duolingo-android/.git/hooks/pre-commit
  
  cp ~/.duolingo-hook-backups/pavanduo_precommit_checklist.20241215_161900.md \
     ~/duolingo-checklists/pavanduo_precommit_checklist.md
  
  chmod +x ~/Workspace/Android/duolingo-android/.git/hooks/pre-commit

To reinstall fresh:
  ./install_private_hook.sh
```

### What Got Removed

✅ Hook: `~/Workspace/Android/duolingo-android/.git/hooks/pre-commit`  
✅ Checklist: `~/duolingo-checklists/pavanduo_precommit_checklist.md`  
✅ Empty directory: `~/duolingo-checklists/`

### What Got Backed Up

All removed files saved to: `~/.duolingo-hook-backups/`

Files:
- `pre-commit.20241215_161900` (hook script)
- `pavanduo_precommit_checklist.20241215_161900.md` (your rules)

**Safe:** You can restore anytime with exact commands provided!

### Restore from Backup

```bash
# Copy both files back
cp ~/.duolingo-hook-backups/pre-commit.20241215_161900 \
   ~/Workspace/Android/duolingo-android/.git/hooks/pre-commit

mkdir -p ~/duolingo-checklists
cp ~/.duolingo-hook-backups/pavanduo_precommit_checklist.20241215_161900.md \
   ~/duolingo-checklists/pavanduo_precommit_checklist.md

# Make hook executable
chmod +x ~/Workspace/Android/duolingo-android/.git/hooks/pre-commit
```

Now it's back!

---

## 🚀 Complete Example: Full Lifecycle

### Initial Setup (One Time)

```bash
# 1. Generate your checklist
cd ~/Workspace/"PR Analysis 2025-26"/contributions-insights-toolkit
toolkit init duolingo/duolingo-android --period 26W --user pavanduo:2024-06-09
toolkit checklist pavanduo

# 2. Install the hook
./install_private_hook.sh
```

### Daily Use (Automatic)

```bash
# Just work normally in duolingo-android
cd ~/Workspace/Android/duolingo-android

# Make changes
vim SomeFile.kt

# Commit as usual
git add SomeFile.kt
git commit -m "Add feature"

# Hook runs automatically, shows relevant checklist
# Press 'y' to proceed, 'n' to abort
```

### Update Every 3-6 Months

```bash
cd ~/Workspace/"PR Analysis 2025-26"/contributions-insights-toolkit

# Get fresh data
toolkit init duolingo/duolingo-android --period 26W --user pavanduo:2024-06-09

# Regenerate checklist
toolkit checklist pavanduo

# Deploy update
cp output/pavanduo_precommit_checklist.md ~/duolingo-checklists/
```

### Uninstall When Done

```bash
cd ~/Workspace/"PR Analysis 2025-26"/contributions-insights-toolkit

# Safe removal with backups
./uninstall_private_hook.sh
```

---

## ⚡ Quick Reference

| Task | Command |
|------|---------|
| **Generate** | `toolkit checklist pavanduo` |
| **Install** | `./install_private_hook.sh` |
| **Use** | `git commit` (automatic) |
| **Update** | `toolkit checklist pavanduo` → `cp output/...` |
| **Uninstall** | `./uninstall_private_hook.sh` |

---

## 🎯 Pro Tips

### 1. Emergency Bypass

If you need to commit urgently without the hook:

```bash
git commit --no-verify -m "emergency fix"
```

**Use sparingly!** The hook exists to help you.

### 2. Check What's Installed

```bash
# Check hook exists
ls -la ~/Workspace/Android/duolingo-android/.git/hooks/pre-commit

# Check checklist exists  
ls -la ~/duolingo-checklists/pavanduo_precommit_checklist.md

# Preview checklist
cat ~/duolingo-checklists/pavanduo_precommit_checklist.md | less
```

### 3. Temporarily Disable

```bash
# Disable (rename)
cd ~/Workspace/Android/duolingo-android
mv .git/hooks/pre-commit .git/hooks/pre-commit.disabled

# Re-enable (rename back)
mv .git/hooks/pre-commit.disabled .git/hooks/pre-commit
```

### 4. Verify Hook is Working

```bash
cd ~/Workspace/Android/duolingo-android

# Stage a test file
git add SomeExperiment.kt

# Try to commit (hook will run)
git commit -m "test"

# Press 'n' to abort, then unstage
git reset
```

---

## 🐛 Troubleshooting

### Hook Not Running

```bash
# Check if executable
ls -la ~/Workspace/Android/duolingo-android/.git/hooks/pre-commit

# Make executable if needed
chmod +x ~/Workspace/Android/duolingo-android/.git/hooks/pre-commit
```

### Checklist Not Found

```bash
# Verify checklist exists
ls -la ~/duolingo-checklists/pavanduo_precommit_checklist.md

# Reinstall if missing
cd ~/Workspace/"PR Analysis 2025-26"/contributions-insights-toolkit
./install_private_hook.sh
```

### Hook Shows Nothing

**This is normal!** The hook only shows sections relevant to your staged files.

To test:
```bash
# Stage a file with experiments
git add *Experiment*.kt

# Now commit - you'll see "Experiment Best Practices"
git commit -m "test"
```

---

## 📚 More Information

- **Full Documentation:** `PRIVATE_HOOK_GUIDE.md`
- **Feature Guide:** `docs/guides/features.md`
- **Installation Details:** Comments in `install_private_hook.sh`

---

## ❓ FAQ

**Q: How often should I regenerate my checklist?**  
A: Every 3-6 months, or when you notice patterns changing.

**Q: Can I customize the hook?**  
A: Yes! Edit `~/Workspace/Android/duolingo-android/.git/hooks/pre-commit`

**Q: What if I accidentally delete the checklist?**  
A: Run `./install_private_hook.sh` again, or restore from `~/.duolingo-hook-backups/`

**Q: Does this replace linters?**  
A: No! This catches **human patterns** (logic, design). Linters catch **syntax** (style, errors).

**Q: Can teammates see I'm using this?**  
A: No. It's 100% local and invisible.

---

**Now you know the complete workflow!** 🎉

Generate → Install → Use → Update → Uninstall

