# Private Pre-Commit Hook Guide

## 🎯 Purpose

Install your **personal** code review checklist as a private, local git hook in `duolingo-android` that:
- ✅ Runs automatically on every commit
- ✅ Shows only relevant sections based on your changes
- ✅ Is completely invisible to others (no trace in remote repo)
- ✅ Never mentioned in `.gitignore` (`.git/hooks/` is already ignored by git)

## 🚀 Quick Start

```bash
# From contributions-insights-toolkit directory
./install_private_hook.sh
```

That's it! Your personal checklist is now active in `duolingo-android`.

---

## 🔒 Privacy Guarantee

### Where Things Live

| Component | Location | Tracked? | Visible? |
|-----------|----------|----------|----------|
| **Checklist** | `~/duolingo-checklists/` | ❌ No | ❌ Private |
| **Hook** | `duolingo-android/.git/hooks/pre-commit` | ❌ No | ❌ Private |
| **Hook script** | Never in repo | ❌ No | ❌ Private |

### Why It's Completely Private

1. **`.git/hooks/` is NEVER tracked by git** - this is a git design principle
2. **Checklist stored outside repo** - in your home directory
3. **No `.gitignore` entry needed** - hooks are automatically ignored
4. **No trace in commits, branches, or remote** - completely local

### What Others See

**Nothing.** Your hook is 100% invisible to:
- Teammates
- Code reviewers
- CI/CD pipelines
- Git history
- GitHub/GitLab/etc.

---

## 🧠 How It Works

### Smart Detection

The hook analyzes your staged changes and shows **only relevant sections**:

| You're Changing | Hook Shows |
|----------------|-----------|
| `*Test.kt` files | Testing Principles |
| Code with `getConditionAndTreat()` | Experiment Best Practices |
| Code with `Flowable`, `subscribe` | RxJava & Reactive Patterns |
| `.xml`, `compose`, `View.kt` files | UI/UX Best Practices |
| `.kt` files (general) | Kotlin Idioms |

### Example Flow

```bash
# You make changes to experiment code
git add MyExperiment.kt

# You commit
git commit -m "Add new experiment"

# Hook detects experiment code and shows:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
## Experiment Best Practices

☑️ Call getConditionAndTreat() AFTER eligibility checks to prevent overtreatment
   (Seen 8x in your past reviews)

☑️ Pass TreatmentRecord as parameter, don't fetch inside methods
   (Seen 2x in your past reviews)

...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Did you review the relevant items above? (y/n)
```

If you press `y`, commit proceeds. If `n`, commit is aborted.

---

## 📋 Your Checklist

**File:** `output/<username>_precommit_checklist.md`  
**Generated from:** 674 real code review comments  
**Check rules:** 26 actionable items across 6 categories

### Categories

1. **Testing Principles** (7 rules)
   - Use real/fake objects instead of mocks
   - Make mocks strict - avoid `any()`
   - Tests verify public behavior

2. **Experiment Best Practices** (5 rules) ⚠️ **Most common feedback!**
   - Call `getConditionAndTreat()` AFTER eligibility checks
   - Pass TreatmentRecord as parameter
   - Use client-side experiments for logged-out users

3. **UI/UX & Android Best Practices** (4 rules)
   - Use View Binding instead of findViewById
   - Use standard `isEnabled` for button states
   - Prefer Jetpack Compose for new UI

4. **Kotlin Idioms** (4 rules)
   - Avoid nullable types when null isn't valid
   - Use sealed classes for state machines
   - Avoid `@JvmOverloads` (forbidden by lint)

5. **RxJava & Reactive Patterns** (4 rules)
   - Return Flowable/Observable, let callers control lifecycle
   - Avoid nested subscriptions
   - Add `unsubscribeOnCleared()` in ViewModels

6. **Code Quality & Readability** (2 rules)
   - Use descriptive names
   - Follow team naming conventions

---

## 🛠️ Management

### Update Your Checklist

If you regenerate your checklist with new data:

```bash
# From contributions-insights-toolkit
cp output/<username>_precommit_checklist.md ~/duolingo-checklists/
```

### Temporarily Bypass (Emergencies Only)

```bash
git commit --no-verify -m "emergency fix"
```

**⚠️ Use sparingly!** The hook exists to help you avoid review feedback.

### Uninstall

```bash
# Safe uninstall with backups
./uninstall_private_hook.sh
```

The uninstaller will:
- ✅ Verify it's OUR hook (not someone else's)
- ✅ Back up everything before removing
- ✅ Ask for confirmation
- ✅ Provide restore instructions
- ✅ Only remove what WE installed

### Re-install

```bash
# From contributions-insights-toolkit
./install_private_hook.sh
```

---

## 🎨 Customization

The hook script is at:  
`~/Workspace/Android/duolingo-android/.git/hooks/pre-commit`

You can edit it to:
- Adjust detection patterns
- Add new sections
- Change the prompt behavior
- Make it non-interactive (auto-pass)

Example: Make it non-interactive (just display, don't block):

```bash
# Replace the interactive prompt with:
if [ "$SHOW_CHECKLIST" = true ]; then
    echo ""
    echo "📋 Review these patterns from your past feedback:"
    # No read prompt - just continues
fi
```

---

## 🧪 Testing

Test without actually committing:

```bash
cd ~/Workspace/Android/duolingo-android

# Stage some experiment code
git add some_experiment.kt

# See what the hook would show (it will run, press 'n' to abort)
git commit -m "test"
# Hook runs → shows Experiment Best Practices → press 'n' to abort

# Unstage
git reset
```

---

## 📊 Value Proposition

### Before Hook

- ❌ Forget common patterns
- ❌ Get same feedback repeatedly (overtreatment × 8!)
- ❌ Multiple review rounds
- ❌ Slower PR cycle

### After Hook

- ✅ Automatic reminders based on YOUR patterns
- ✅ Catch issues before pushing
- ✅ Fewer review comments
- ✅ Faster PR approvals
- ✅ Learn from past feedback

### ROI

**Your top issue:** Experiment overtreatment (8 occurrences)

If this hook prevents **just 2 review rounds** on future PRs, you've saved:
- **Your time:** 30-60 minutes addressing feedback
- **Reviewer time:** 15-30 minutes re-reviewing
- **Cycle time:** 1-2 days waiting for re-review

**Over a year:** Dozens of hours saved, faster feature delivery.

---

## ❓ FAQ

**Q: Can others see I'm using this?**  
A: No. It's completely local and invisible.

**Q: Will it slow down my commits?**  
A: No. Detection takes ~50-100ms. You won't notice.

**Q: What if I want to disable it temporarily?**  
A: Rename the hook: `mv .git/hooks/pre-commit .git/hooks/pre-commit.disabled`

**Q: Can I use this for other repos?**  
A: Yes! Just adjust the `TARGET_REPO` in the installer script.

**Q: What if the hook breaks?**  
A: Just delete it: `rm .git/hooks/pre-commit`. Your commits will work normally.

**Q: Can I share this with teammates?**  
A: Sure! But each person should generate their OWN checklist from THEIR review data.

**Q: Does this replace linters?**  
A: No. This is **human patterns** (overtreatment, test design, etc.), not code style.

---

## 🏆 Success Metrics

Track your improvement:

```bash
# Count review comments on your PRs before/after using the hook
# Before: 8-12 comments per PR
# After: 2-4 comments per PR
```

---

## ⚠️ Important Notes

### Existing Pre-Commit Hooks

**What if duolingo-android already has a pre-commit hook?**

The installer will **overwrite** it. If you need both hooks:

1. Back up existing hook:
```bash
cp ~/Workspace/Android/duolingo-android/.git/hooks/pre-commit ~/existing-hook.backup
```

2. Install our hook:
```bash
./install_private_hook.sh
```

3. Merge both hooks manually:
```bash
# Edit the hook to run both
nano ~/Workspace/Android/duolingo-android/.git/hooks/pre-commit
```

**In practice:** duolingo-android likely doesn't have local hooks (they use CI/CD), so this is rare.

---

## 🔧 Troubleshooting

### Hook not running

```bash
# Check if hook exists
ls -la ~/Workspace/Android/duolingo-android/.git/hooks/pre-commit

# Check if executable
chmod +x ~/Workspace/Android/duolingo-android/.git/hooks/pre-commit
```

### Checklist not found

```bash
# Verify checklist exists
ls -la ~/duolingo-checklists/<username>_precommit_checklist.md

# Reinstall if missing
./install_private_hook.sh
```

### Hook shows nothing

**This is normal!** The hook only shows sections relevant to your staged changes.

To test, stage a file with experiments:
```bash
git add *Experiment*.kt
git commit -m "test"
```

---

## 📚 Related

- **Generate checklist:** `toolkit checklist <username>`
- **Full analysis:** `toolkit init <repo> --user <username>`
- **Documentation:** See `docs/guides/features.md`

---

**Remember:** This is YOUR personal quality tool. Use it to internalize patterns and level up! 🚀

