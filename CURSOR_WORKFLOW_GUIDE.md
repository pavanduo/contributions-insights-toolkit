# 🎯 Cursor-Native Deterministic Workflow

## Why This Approach?

**The team uses Cursor** → Claude is already available, no API needed!

**Determinism = Caching:** 
- Claude analyzes data ONCE in Cursor
- Saves results to `advice_items.json`
- That JSON is the deterministic cache
- Same JSON → same HTML/Markdown every time
- No need to re-run analysis

**No API calls, no randomness, fully reproducible.**

---

## 🔄 Complete Workflow

### 1️⃣ Prepare Data (Scripts)

```bash
# Ensure 100% code coverage for all comments
python prepare_comments_100_percent_real_code.py

# Format into analyzable structure
python claude_deep_analysis.py
```

**Output:** `output/<username>/items_for_claude_analysis.txt`

---

### 2️⃣ Claude Analysis in Cursor (Manual, One-Time)

Open Cursor Chat and ask Claude:

```
Read output/pavanduo/items_for_claude_analysis.txt

This file contains forests (multiple comments on same PR+file) and single paths 
(standalone comments), each with full code context.

Please analyze ALL items systematically:

For each forest/path:
1. Identify the core pattern/issue being discussed
2. Extract actionable advice with:
   - category: (e.g., "RxJava & Reactive Patterns", "Testing", "Kotlin Idioms")
   - title: Clear, actionable title (e.g., "Wrap observables in Flowable.defer{}")
   - what: What pattern/issue is this about?
   - where: Where does this apply?
   - why: Why is this important?
   - how: How to fix/implement it?
   - confidence: HIGH/MEDIUM/LOW based on clarity and impact
   - code_example: (optional) Before/after code example

Save all extracted advice items to: output/pavanduo/advice_items.json

Format as JSON array:
[
  {
    "category": "...",
    "title": "...",
    "what": "...",
    "where": "...",
    "why": "...",
    "how": "...",
    "confidence": "HIGH",
    "code_example": "..."
  },
  ...
]

Sort items by (category, title) for determinism.
Be thorough - aim for 100+ high-quality advice items.
```

**Claude will:**
- Read all 172 forests/paths
- Extract patterns and advice
- Save to `output/pavanduo/advice_items.json`

**This JSON becomes the deterministic cache!**

---

### 3️⃣ Generate HTML (Script)

```bash
python generate_final_checklist_html.py pavanduo
```

- Loads from `advice_items.json`
- Generates beautiful HTML checklist
- Output: `output/pavanduo/claude_deep_analysis_checklist.html`

---

### 4️⃣ Generate Markdown (Script)

```bash
python generate_markdown_checklist.py pavanduo
```

- Loads from `advice_items.json`
- Generates markdown for pre-commit hook
- Output: `output/pavanduo_precommit_checklist.md`

---

### 5️⃣ Install Hook (Optional)

```bash
TARGET_REPO=~/Workspace/Android/duolingo-android \
USERNAME=pavanduo \
./scripts/pre_checks/install_private_hook.sh
```

---

## 🔐 Determinism Guarantee

**Key insight:** Determinism comes from the JSON cache, not from re-running AI.

```
Claude analyzes → advice_items.json → HTML + Markdown
                       ↑
                  Cached Results
                  (Deterministic Source)
```

**Same JSON = Same output every time**

To regenerate checklist with new PRs:
1. Fetch fresh data
2. Have Claude re-analyze (creates new JSON)
3. Scripts load from updated JSON

---

## ✅ Why This Works

1. **No API calls** - Claude in Cursor does everything
2. **One-time analysis** - Results cached in JSON
3. **Fully deterministic** - JSON never changes unless re-generated
4. **Team-friendly** - Everyone has Cursor with Claude
5. **Scalable** - Works for any user, any PR history
6. **Testable** - Compare JSON files to verify consistency

---

## 🎓 For New Team Members

1. Install Cursor (has Claude built-in)
2. Clone repo and fetch your PR data
3. Follow steps 1-5 above
4. Your personal checklist will be ready!

No API keys, no external services, just Cursor + Claude.

---

_Last updated: 2025-01-16_
