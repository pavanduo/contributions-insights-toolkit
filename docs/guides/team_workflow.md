# Team Workflow - Generate Your Pre-Commit Checklist in Cursor

## 🎯 **For Duolingo Android Team Members**

Since everyone uses Cursor, you can generate your personalized pre-commit checklist **for FREE** using Claude directly in Cursor!

---

## 📋 **Prerequisites**

1. ✅ **Cursor IDE** installed
2. ✅ **GitHub CLI** configured (`gh auth status`)
3. ✅ **Python 3.8+** with dependencies:
   ```bash
   pip install -r requirements.txt
   ```

---

## 🚀 **Quick Start (3 Commands + 1 Chat)**

### **Step 1: Fetch Your PR Data**

```bash
python fetch_fresh_data.py <your-github-username>
```

**Example:**
```bash
python fetch_fresh_data.py pavanduo
```

**What it does:**
- Fetches all your PRs from `duolingo/duolingo-android`
- Saves PR list and comments to `data/<username>/`

---

### **Step 2: Prepare Code Context**

```bash
python prepare_comments_100_percent_real_code.py
```

**What it does:**
- Fetches actual code for every comment (100% coverage!)
- Tries PR diffs → file content at HEAD → file content at BASE → comment text fallback
- Saves to `output/<username>/comments_with_full_code.json`

**Expected output:**
```
✅ Processing complete!
📊 Total comments: 458
   - Real code from GitHub: 427 (93.2%)
   - Comment-based context: 28 (6.1%)
   - Inline code snippets: 3 (0.7%)
📄 Saved to: output/pavanduo/comments_with_full_code.json
```

---

### **Step 3: Format for Claude Analysis**

```bash
python claude_deep_analysis.py
```

**What it does:**
- Groups comments into "forests" (discussions with multiple comments) and "single paths" (standalone comments)
- Formats everything into a readable text file for Claude
- Saves to `output/<username>/items_for_claude_analysis.txt`

**Expected output:**
```
✅ All 172 items formatted for analysis
📄 Saved to: output/pavanduo/items_for_claude_analysis.txt
```

---

### **Step 4: Ask Claude in Cursor to Analyze**

Open **Cursor Chat** (Cmd+L) and paste this:

```
Please read output/<username>/items_for_claude_analysis.txt and perform 
a deep analysis of all forests and single paths.

For each item, extract high-quality, actionable advice following the 
"Flowable.defer {}" standard with:
- WHAT: The pattern/issue
- WHERE: Context in code
- WHY: Why it matters
- HOW: Concrete solution
- CONFIDENCE: HIGH/MEDIUM/LOW
- CODE_EXAMPLE: Before/after (optional)

Then code all the extracted advice items into generate_final_checklist_html.py 
as the ADVICE_ITEMS array, replacing the existing items.

Work through all items systematically. This will take time, but ensure 
every item gets the deep semantic analysis it deserves.
```

**What Claude will do:**
1. Read your formatted analysis file (may take 2-3 messages to read all 172 items)
2. Analyze each forest (discussion) and single path (standalone comment)
3. Extract the ESSENCE and patterns from code review discussions
4. Generate high-quality advice with full context
5. Code them into `generate_final_checklist_html.py`

**Time estimate:** 10-20 minutes of chat interaction

---

### **Step 5: Generate Your HTML Checklist (for viewing)**

```bash
python generate_final_checklist_html.py
```

**Output:**
```
✅ Generated comprehensive pre-commit checklist!
📄 Saved to: output/<username>/claude_deep_analysis_checklist.html
📊 Total advice items: 138
```

---

### **Step 6: Generate Markdown Checklist (for pre-commit hook)**

```bash
python generate_markdown_checklist.py <your-username>
```

**Example:**
```bash
python generate_markdown_checklist.py pavanduo
```

**What it does:**
- Converts your 138 HTML advice items to Markdown format
- Creates a checklist compatible with the pre-commit hook
- Saves to `output/<username>_precommit_checklist.md`

**Output:**
```
✅ Markdown checklist generated!
📄 Saved to: output/pavanduo_precommit_checklist.md
📊 Total items: 138
   - 🔴 HIGH: 33
   - 🟡 MEDIUM: 63
   - 🟢 LOW: 42
```

---

### **Step 7: Install Pre-Commit Hook (Optional but Recommended)**

```bash
TARGET_REPO=/path/to/duolingo-android USERNAME=<your-username> ./scripts/install_private_hook.sh
```

**Example:**
```bash
TARGET_REPO=~/Workspace/Android/duolingo-android USERNAME=pavanduo ./scripts/install_private_hook.sh
```

**What it does:**
- ✅ Copies markdown checklist to `$HOME/duolingo-checklists/`
- ✅ Installs smart pre-commit hook in `duolingo-android/.git/hooks/`
- ✅ Hook shows relevant sections before each commit
- ✅ Interactive confirmation before allowing commit
- ✅ Completely private (not tracked by git)

**Hook Features:**
- 🎯 **Smart Section Detection**: Only shows sections relevant to your changes
  - Detects: RxJava, Experiments, Tests, UI, Kotlin, etc.
- 🚦 **Confidence Badges**: 🔴 HIGH, 🟡 MEDIUM, 🟢 LOW
- ✋ **Interactive Confirmation**: Asks if you've reviewed before commit
- 🔇 **Silent Mode**: Only activates when relevant patterns detected
- 🚫 **Emergency Bypass**: Use `--no-verify` flag if needed

---

### **Step 8: View Your HTML Checklist**

```bash
open output/<username>/claude_deep_analysis_checklist.html
```

Or just double-click the HTML file in Finder/Explorer.

---

## 🎨 **What You'll Get**

### **Beautiful HTML Checklist with:**
- 📊 **Category Organization** (13 categories: RxJava, Architecture, Testing, etc.)
- 🎯 **Confidence Badges** (HIGH/MEDIUM/LOW for each advice item)
- 💡 **WHAT/WHERE/WHY/HOW** for every single item
- 💻 **Code Examples** with before/after
- 📍 **Source Tracking** (which PRs each pattern came from)
- 🔍 **Searchable & Interactive** (click to expand details)

### **Example Advice Items:**

```
✅ Wrap dependency observables in Flowable.defer {} to delay execution
   WHAT: Observable executing during construction
   WHERE: Constructor/field initialization  
   WHY: Dependencies shouldn't execute until subscription
   HOW: Wrap in Flowable.defer {} to delay
   CONFIDENCE: HIGH
   [Code Example: Before/After]
```

---

## 💡 **Tips for Best Results**

### **1. Use Recent PRs**
The more recent your PRs, the more relevant the advice. Ideally last 6-12 months.

### **2. Include Diverse PRs**
Mix of features, bug fixes, refactors gives better coverage.

### **3. Quality Over Quantity**
Even 50 PRs with good code reviews can generate 100+ high-quality advice items.

### **4. Iterate with Claude**
If some advice seems off, ask Claude to refine:
```
"The advice about X doesn't seem right. Can you re-analyze PR #123 
and provide more specific guidance?"
```

### **5. Customize Categories**
If you want different categories, tell Claude:
```
"Instead of Android categories, focus on: Performance, Security, 
Accessibility, Testing"
```

---

## 🔄 **Updating Your Checklist**

### **Add New PRs:**
```bash
# Re-fetch with new PRs
python fetch_fresh_data.py <username>

# Re-prepare code context
python prepare_comments_100_percent_real_code.py

# Re-format
python claude_deep_analysis.py

# Ask Claude to analyze new items and merge with existing advice
```

### **Incremental Updates:**
Tell Claude:
```
"I have 10 new PRs. Please analyze only the new forests/paths 
and add any new advice items to the existing checklist."
```

---

## 🆚 **Why Use Cursor (Not API)?**

| Feature | Cursor (FREE) | API ($1/run) |
|---------|---------------|--------------|
| **Cost** | $0 | ~$1 |
| **Quality** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **Context** | Full codebase | Comments only |
| **Interactive** | Yes - can refine | No |
| **Rate Limits** | None | API limits |
| **Team Sharing** | Easy in Cursor | Requires key |

**For internal team use with Cursor, the Cursor-native workflow is clearly superior!**

---

## 🐛 **Troubleshooting**

### **"GitHub API rate limit"**
```bash
gh auth refresh
```

### **"File not found"**
Make sure you run the scripts in order (Step 1 → Step 2 → Step 3).

### **"TLS certificate error"**
Run commands outside sandbox or use `required_permissions: ['all']`.

### **"Claude didn't analyze all items"**
Ask Claude:
```
"Continue analyzing the remaining items. We're at item X/172."
```

---

## 📊 **Example Output Statistics**

From **pavanduo's** analysis:
- **458 comments** analyzed from **82 PRs**
- **172 forests/paths** identified
- **138 unique advice items** extracted
- **13 categories** covered
- **~2 hours** of Claude analysis time in Cursor
- **$0 cost** (free in Cursor!)

Your results will vary based on your PR history!

---

## 🎯 **Team Best Practices**

### **1. Share Your Checklists**
Create a team repo of everyone's checklists:
```
team-checklists/
├─ pavanduo.html
├─ engineer2.html
└─ engineer3.html
```

### **2. Compare Patterns**
Look for common patterns across team members - those are team-wide issues!

### **3. Create Team Checklist**
Merge individual checklists into a master team checklist:
```
"Claude, merge advice items from pavanduo.html and engineer2.html, 
deduplicating similar items and keeping the best explanation."
```

### **4. Integrate with Pre-Commit Hooks**
Use the checklist as a reference in your pre-commit hook docs.

### **5. Quarterly Updates**
Re-generate checklists quarterly to capture new patterns.

---

## 🚀 **Ready to Start?**

```bash
# 1. Fetch your data
python fetch_fresh_data.py <your-username>

# 2. Prepare code context
python prepare_comments_100_percent_real_code.py

# 3. Format for Claude
python claude_deep_analysis.py

# 4. Open Cursor and ask Claude to analyze!
```

**Questions?** Ask in #android-tooling or ping @pavan!

---

## 📚 **Additional Resources**

- [Full Architecture Guide](automated_checklist.md)
- [Best Practices](best_practices.md)
- [Features Overview](features.md)
- [Getting Started](getting_started.md)

---

**Generated with ❤️ by Claude in Cursor**
