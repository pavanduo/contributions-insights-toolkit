# Private Pre-Commit Hook System

**Install personal code review checklists as private, local pre-commit hooks**

---

## 📚 Documentation

Choose the right guide for your needs:

| Document | Purpose | Read Time |
|----------|---------|-----------|
| **[Quickstart](quickstart.md)** | Get started in 2 minutes | 2 min |
| **[User Guide](user-guide.md)** | Complete workflow (install → use → update) | 15 min |
| **[Reference](reference.md)** | Advanced topics & troubleshooting | Reference |

---

## 🎯 What This Does

Analyzes your past code review comments and generates a **personal pre-commit checklist** that:

✅ Shows only **relevant** sections based on staged files  
✅ Runs **locally** (completely invisible to teammates)  
✅ **Auto-merges** with existing project hooks (linters, formatters)  
✅ **Never blocks** project tools  

---

## ⚡ Quick Example

```bash
# Generate your checklist
cit generate-pre-checks <username>

# Install (auto-merges with existing hooks)
TARGET_REPO=~/code/my-project USERNAME=<username> ./scripts/install_private_hook.sh

# Hook runs automatically on commits
git commit -m "Add feature"
# → Shows your personalized checklist for relevant code
```

---

## 🔒 Privacy Guaranteed

- Lives in `.git/hooks/` (never tracked by Git)
- Checklist stored outside repository
- Completely invisible to CI/CD, teammates, remote
- No traces anywhere

---

## 📖 Documentation Structure

### [Quickstart](quickstart.md)
**For:** First-time users  
**Contains:** Minimum steps to get running

### [User Guide](user-guide.md)
**For:** Complete workflow understanding  
**Contains:**
- Detailed installation
- Daily usage patterns
- Updating your checklist
- Safe uninstallation
- Common scenarios

### [Reference](reference.md)
**For:** Advanced users & troubleshooting  
**Contains:**
- Merging with existing hooks
- Customization options
- Technical architecture
- Troubleshooting guide
- Edge cases

---

## 🚀 Next Steps

**New user?** → Start with [Quickstart](quickstart.md)  
**Need details?** → See [User Guide](user-guide.md)  
**Have issues?** → Check [Reference](reference.md)

---

**Back to:** [Main Documentation](../)


