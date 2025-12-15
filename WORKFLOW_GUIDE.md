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
  --user <username>:2024-06-09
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
toolkit checklist <username>
```

**What this does:**
- Reads your analyzed code review data
- Extracts recurring patterns and themes
- Groups feedback into actionable categories
- Generates checklist with frequency counts
- **NEW:** Offers to install the hook automatically! ✨

**Interactive Prompts:**
```
✅ Checklist generated: output/<username>_precommit_checklist.md

🪝 Would you like to install this as a private pre-commit hook?
   (Completely invisible to others, runs locally only)

Install hook now? [Y/n]: y

Enter target repository path [~/Workspace/Android/duolingo-android]: 
```

**Output:** `output/<username>_precommit_checklist.md`

**Contents:**
```markdown
# Android Pre-Commit Checklist
**Engineer:** <username> | **Based on:** 674 code review comments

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
   ✅ Checklist copied to: ~/duolingo-checklists/<username>_precommit_checklist.md

🪝 Installing pre-commit hook...
   ✅ Hook installed at: ~/Workspace/Android/duolingo-android/.git/hooks/pre-commit

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ INSTALLATION COMPLETE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📍 Your checklist: ~/duolingo-checklists/<username>_precommit_checklist.md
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
| **Checklist** | `~/duolingo-checklists/<username>_precommit_checklist.md` | Your personal rules |
| **Hook Script** | `~/Workspace/Android/duolingo-android/.git/hooks/pre-commit` | Runs on commit |

### Files Structure

```
~/duolingo-checklists/
└── <username>_precommit_checklist.md    ← Your rules (outside repo)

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

---

### 📋 Scenario 1: Update Checklist Content (Most Common)

After analyzing more PRs or refining patterns:

**Step 1:** Re-analyze with fresh data

```bash
cd ~/Workspace/"PR Analysis 2025-26"/contributions-insights-toolkit

# Analyze last 26 weeks (gets latest reviews)
toolkit init duolingo/duolingo-android \
  --period 26W \
  --user <username>:2024-06-09
```

**Step 2:** Regenerate checklist

```bash
toolkit checklist <username> --auto-install
```

**Or manually update:**

```bash
toolkit checklist <username>
./update_checklist.sh
```

**What the update script does:**
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 CHANGES:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Lines:    245 → 267
  Sections: 5 → 6

  🆕 New categories:
     ## Performance Optimization

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Update checklist? (y/n) y

📦 Backing up current checklist...
🔄 Updating checklist...

✅ UPDATE COMPLETE

✨ Your checklist is now up-to-date!

🪝 Hook: Will use new checklist on next commit

ℹ️  NOTE: The hook reads the checklist file at runtime,
   so no hook reinstall needed - it's already active!
```

**How it works:**
- ✅ Shows diff summary (lines, sections, new categories)
- ✅ Backs up old checklist automatically
- ✅ Replaces checklist at `~/duolingo-checklists/`
- ✅ Hook reads file at runtime → changes take effect **immediately**
- ✅ No hook reinstall needed!

**When to use:** After analyzing new PRs, tweaking patterns, or adding categories

---

### 🔧 Scenario 2: Update Hook Logic (Rare)

If toolkit itself is updated with new hook features or bug fixes:

```bash
./install_private_hook.sh
```

**What happens:**
```
🔍 Existing pre-commit hook detected
📦 Backed up to: ~/.duolingo-hook-backups/pre-commit.existing.20241215_165307
✅ Detected: pre-commit framework (linters/formatters)
🔧 Strategy: MERGE (Personal checklist → Existing hooks)

✅ Hook reinstalled with new logic

🔗 HOOK STRUCTURE:
   1. Your personal checklist (non-blocking)
   2. Project hooks (existing, required)
```

**How it works:**
- ✅ Detects existing merged hook
- ✅ Backs up current hook
- ✅ Reinstalls with new logic
- ✅ Preserves project hooks (auto-merge)

**When to use:** After updating the toolkit itself, or if hook behavior changes

---

### Verify Update

```bash
# Check modification time
ls -lh ~/duolingo-checklists/<username>_precommit_checklist.md

# Preview content
head -30 ~/duolingo-checklists/<username>_precommit_checklist.md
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

### Smart Uninstall (Handles Merged Hooks)

```bash
cd ~/Workspace/"PR Analysis 2025-26"/contributions-insights-toolkit

./uninstall_private_hook.sh
```

**Intelligent:** Detects if hook is merged or standalone and handles appropriately!

---

### What Happens: Merged Hook (Most Common)

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🗑️  Uninstalling Private Pre-Commit Hook
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Found installed components:
  ✅ Pre-commit hook: ~/Workspace/Android/duolingo-android/.git/hooks/pre-commit (MERGED)
  ✅ Checklist: ~/duolingo-checklists/<username>_precommit_checklist.md

Proceed with uninstall? (y/n) y

📦 Backing up current hook...
🔧 Detected MERGED hook - restoring original project hook...
📂 Found original hook backup: ~/.duolingo-hook-backups/pre-commit.existing.20241215_165307
♻️  Restoring original project hook...
   ✅ Original project hook restored

📦 Backing up checklist...
🗑️  Removing checklist...
   ✅ Checklist removed

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ UNINSTALL COMPLETE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔗 RESULT:
   ✅ Personal checklist removed
   ✅ Original project hooks restored
   → Your project's linters/formatters still work!

📦 Backups saved to: ~/.duolingo-hook-backups/
```

**Key Feature:** For merged hooks, it **restores** the original project hook (linters, formatters) instead of deleting everything!

---

### What Happens: Standalone Hook (Less Common)

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🗑️  Uninstalling Private Pre-Commit Hook
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Found installed components:
  ✅ Pre-commit hook: ~/Workspace/Android/duolingo-android/.git/hooks/pre-commit (STANDALONE)
  ✅ Checklist: ~/duolingo-checklists/<username>_precommit_checklist.md

Proceed with uninstall? (y/n) y

📦 Backing up hook...
🗑️  Removing standalone hook...
   ✅ Hook removed

📦 Backing up checklist...
🗑️  Removing checklist...
   ✅ Checklist removed

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ UNINSTALL COMPLETE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔗 RESULT:
   ✅ Personal checklist removed
   ✅ Hook removed
```

---

### What Got Removed

| Component | Merged Hook Behavior | Standalone Hook Behavior |
|-----------|---------------------|-------------------------|
| **Personal Checklist** | ✅ Removed | ✅ Removed |
| **Hook File** | ♻️ Restored to original | 🗑️ Deleted |
| **Project Hooks** | ✅ Preserved! | N/A |

**Critical:** In merged mode, your project's linters/formatters keep working after uninstall!

---

### What Got Backed Up

All removed/replaced files saved to: `~/.duolingo-hook-backups/`

Files:
- `pre-commit.before_uninstall.20241215_161900` (merged hook)
- `pre-commit.existing.20241215_165307` (original project hook)
- `<username>_precommit_checklist.20241215_161900.md` (your rules)

**Safe:** You can restore anytime with exact commands provided!

### Restore from Backup

```bash
# Copy both files back
cp ~/.duolingo-hook-backups/pre-commit.20241215_161900 \
   ~/Workspace/Android/duolingo-android/.git/hooks/pre-commit

mkdir -p ~/duolingo-checklists
cp ~/.duolingo-hook-backups/<username>_precommit_checklist.20241215_161900.md \
   ~/duolingo-checklists/<username>_precommit_checklist.md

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
toolkit init duolingo/duolingo-android --period 26W --user <username>:2024-06-09
toolkit checklist <username>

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
toolkit init duolingo/duolingo-android --period 26W --user <username>:2024-06-09

# Regenerate and update checklist
toolkit checklist <username>
./update_checklist.sh
```

### Uninstall When Done

```bash
cd ~/Workspace/"PR Analysis 2025-26"/contributions-insights-toolkit

# Safe removal with backups
./uninstall_private_hook.sh
```

---

## ⚡ Quick Reference

| Task | Command | Notes |
|------|---------|-------|
| **Generate** | `toolkit checklist <username>` | Creates checklist from analysis |
| **Install** | `./install_private_hook.sh` | Auto-merges with existing hooks |
| **Use** | `git commit` (automatic) | Hook runs on every commit |
| **Update Checklist** | `./update_checklist.sh` | After regenerating checklist |
| **Update Hook** | `./install_private_hook.sh` | When toolkit is updated |
| **Uninstall** | `./uninstall_private_hook.sh` | Restores original hooks |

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
ls -la ~/duolingo-checklists/<username>_precommit_checklist.md

# Preview checklist
cat ~/duolingo-checklists/<username>_precommit_checklist.md | less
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
ls -la ~/duolingo-checklists/<username>_precommit_checklist.md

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

