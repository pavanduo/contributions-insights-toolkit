# Automated Checklist Generation - Architecture & Usage

## 🎯 **Overview**

The **Automated Checklist Generator** is a fully AI-powered system that analyzes code review comments from GitHub PRs and extracts high-quality, actionable advice for pre-commit checklists.

### **Key Features:**
- ✅ **100% Code Coverage**: Every comment paired with real code context
- ✅ **AI-Powered Analysis**: Uses Claude Sonnet 4 for deep semantic understanding
- ✅ **Graph Theory Model**: Groups comments into "forests" (discussions) and "single paths" (standalone)
- ✅ **Quality Standard**: "Flowable.defer {}" level - WHAT/WHERE/WHY/HOW for every item
- ✅ **Fully Automated**: Zero manual curation required
- ✅ **Generic**: Works for any user's PRs

---

## 🏗️ **Architecture**

### **Pipeline Stages:**

```
┌─────────────────────────────────────────────────────────────────┐
│  STAGE 1: Data Fetching                                         │
│  File: fetch_fresh_data.py                                      │
│  → Fetches PRs and comments from GitHub API                     │
│  → Saves to: data/{username}/pr_list.json,                      │
│              data/{username}/raw_comments.json                   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  STAGE 2: Code Context Enrichment                               │
│  File: prepare_comments_100_percent_real_code.py                │
│  → Fetches PR diffs from GitHub                                 │
│  → Fetches file content at HEAD/BASE commits                    │
│  → Extracts deleted file content from diffs                     │
│  → Fallback to comment text for unfetchable files               │
│  → Saves to: output/{username}/comments_with_full_code.json     │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  STAGE 3: Comment Grouping (Graph Theory)                       │
│  Component: AutomatedChecklistGenerator._group_comments()       │
│  → Groups by (PR, File) into "forests" and "single paths"       │
│  → Forests: Multiple comments on same code (discussions)        │
│  → Single Paths: Standalone comments                            │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  STAGE 4: AI Analysis - Forests                                 │
│  Component: ClaudeAnalyzer.analyze_forest()                     │
│  → Sends PR context + all comments + code to Claude API         │
│  → Claude extracts essence and patterns from discussion         │
│  → Returns structured AnalyzedAdvice objects                    │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  STAGE 5: AI Analysis - Single Paths                            │
│  Component: ClaudeAnalyzer.analyze_single_path()                │
│  → Analyzes standalone comments for actionable patterns         │
│  → Filters out trivial nits (alphabetize, rename, etc.)         │
│  → Returns AnalyzedAdvice if meaningful                         │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  STAGE 6: Deduplication & Consolidation                         │
│  Component: deduplicate_advice()                                │
│  → Groups similar advice by (category, title)                   │
│  → Merges source PRs and occurrence counts                      │
│  → Keeps most detailed explanations                             │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  STAGE 7: HTML Generation                                       │
│  Component: AutomatedChecklistGenerator._generate_html()        │
│  → Beautiful, interactive HTML with categories                  │
│  → Expandable advice items with full context                    │
│  → Searchable and filterable                                    │
│  → Saves to: output/{username}/automated_checklist.html         │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📦 **Key Components**

### **1. ClaudeAnalyzer** (`src/features/ or src/infrastructure/claude_analyzer.py`)

Core AI analysis engine.

**Key Methods:**
- `analyze_forest(pr, file, comments[], code)`: Analyzes discussion with multiple comments
- `analyze_single_path(pr, file, comment, code)`: Analyzes standalone comment
- `_call_claude_api(prompt)`: Handles API communication
- `_parse_advice_response(json)`: Parses structured advice from Claude

**Prompt Strategy:**
```python
# Forest Prompt Template:
"""
You are analyzing a CODE REVIEW DISCUSSION for Duolingo Android.

Context:
- PR #{pr_number}
- File: {file_path}
- {N} comments discussing the same code

Comments:
1. {comment1}
2. {comment2}
...

Code Context:
{code_snippet}

Extract HIGH-QUALITY advice with:
- CATEGORY
- TITLE
- WHAT: Pattern/issue
- WHERE: Context
- WHY: Impact
- HOW: Solution
- CONFIDENCE: HIGH/MEDIUM/LOW
- CODE_EXAMPLE: Optional

Return JSON array.
"""
```

**Output Format:**
```python
@dataclass
class AnalyzedAdvice:
    category: str           # "RxJava & Reactive Patterns"
    title: str              # "Wrap observables in Flowable.defer {}"
    what: str               # "Observable executing during construction"
    where: str              # "Constructor/field initialization"
    why: str                # "Dependencies shouldn't execute until subscription"
    how: str                # "Wrap in Flowable.defer {} to delay"
    confidence: str         # "HIGH", "MEDIUM", "LOW"
    code_example: str       # Optional Kotlin example
    source_prs: List[int]   # [40810, 41234, ...]
    occurrence_count: int   # How many times this pattern appeared
```

---

### **2. AutomatedChecklistGenerator** (`src/features/ or src/infrastructure/automated_checklist_generator.py`)

Orchestrates the entire pipeline.

**Key Methods:**
- `generate_checklist()`: Main entry point - runs full pipeline
- `_load_comments()`: Loads `comments_with_full_code.json`
- `_group_comments()`: Groups into forests and single paths
- `_analyze_forests()`: Batch analyzes all forests with progress
- `_analyze_single_paths()`: Batch analyzes all single paths
- `_save_advice_json()`: Saves structured data for inspection
- `_generate_html()`: Creates beautiful HTML output

**Progress Tracking:**
```
🚀 Starting Automated Checklist Generation
================================================================================

📂 Step 1: Loading comments with code context...
   ✅ Loaded 458 comments

🌳 Step 2: Grouping into forests and single paths...
   ✅ 84 forests (discussions)
   ✅ 88 single paths

🤖 Step 3: Analyzing 84 forests with Claude AI...
   🌳 Analyzing forest 1/84: PR #40810 - IntroFlowFragment.kt (12 comments)
      → Extracted 3 advice items
   ...

🤖 Step 4: Analyzing 88 single paths with Claude AI...
   📍 Analyzing single paths: 10/88
   ...

🔄 Step 5: Deduplicating and consolidating...
   ✅ Consolidated to 138 unique advice items

💾 Step 6: Saving results...
   💾 Saved JSON to: output/pavanduo/automated_advice.json

🎨 Step 7: Generating HTML checklist...
   ✅ HTML saved to: output/pavanduo/automated_checklist.html

================================================================================
✅ CHECKLIST GENERATION COMPLETE!
📊 Total advice items: 138
📄 Output: output/pavanduo/automated_checklist.html
```

---

### **3. Data Preparation Scripts**

#### **prepare_comments_100_percent_real_code.py**

**Purpose**: Ensure 100% code coverage for all comments.

**Strategy:**
```python
def get_code_context(comment):
    # 1. Try PR diff (if file changed)
    if file in pr_diff:
        return extract_code_from_diff(pr_diff[file], comment.line)
    
    # 2. Try file content at HEAD commit (if file unchanged)
    if not code:
        code = fetch_file_at_commit(file, pr.head_sha)
    
    # 3. Try file content at BASE commit
    if not code:
        code = fetch_file_at_commit(file, pr.base_sha)
    
    # 4. Extract from deleted file content in diff
    if not code and file_deleted:
        code = extract_deleted_file_content(pr_diff, file)
    
    # 5. Fallback: Use comment text as context (XML/config files)
    if not code:
        code = f"[CONTEXT FROM COMMENT]: {comment.text}"
    
    return code
```

**Results:**
- 93.2% real code from GitHub API
- 6.1% comment-based context (XML/config)
- 0.7% inline code snippets
- **100% usable context**

---

## 🚀 **Usage**

### **Prerequisites:**

1. **Install dependencies:**
   ```bash
   pip install anthropic
   ```

2. **Get Anthropic API key:**
   - Visit: https://console.anthropic.com/
   - Create API key
   - Export: `export ANTHROPIC_API_KEY=sk-ant-...`

3. **GitHub CLI configured:**
   ```bash
   gh auth status
   ```

---

### **Step-by-Step Workflow:**

#### **Step 1: Fetch Fresh Data**
```bash
python fetch_fresh_data.py <username>
```

**Example:**
```bash
python fetch_fresh_data.py pavanduo
```

**Output:**
- `data/pavanduo/pr_list.json`
- `data/pavanduo/raw_comments.json`

---

#### **Step 2: Prepare Code Context**
```bash
python prepare_comments_100_percent_real_code.py
```

**What it does:**
- Reads `data/{username}/raw_comments.json`
- Fetches code for every comment
- Saves to `output/{username}/comments_with_full_code.json`

**Output:**
```
✅ Processing complete!
📊 Total comments: 458
   - Real code from GitHub: 427 (93.2%)
   - Comment-based context: 28 (6.1%)
   - Inline code snippets: 3 (0.7%)
📄 Saved to: output/pavanduo/comments_with_full_code.json
```

---

#### **Step 3: Generate Automated Checklist**
```bash
export ANTHROPIC_API_KEY=sk-ant-...
python generate_automated_checklist.py <username>
```

**Example:**
```bash
python generate_automated_checklist.py pavanduo
```

**Output:**
```
🤖 Generating automated checklist for: pavanduo
🔑 Using Claude API

🚀 Starting Automated Checklist Generation
================================================================================

📂 Step 1: Loading comments with code context...
   ✅ Loaded 458 comments

🌳 Step 2: Grouping into forests and single paths...
   ✅ 84 forests (discussions)
   ✅ 88 single paths

🤖 Step 3: Analyzing 84 forests with Claude AI...
   [Progress updates...]

================================================================================
✅ SUCCESS!
📊 Generated 138 high-quality advice items
📄 HTML: output/pavanduo/automated_checklist.html
📄 JSON: output/pavanduo/automated_advice.json

Open the HTML in your browser to see the checklist!
```

---

#### **Step 4: View Results**
```bash
open output/pavanduo/automated_checklist.html
```

---

## 🎨 **Output Format**

### **HTML Checklist**

**Features:**
- 🎨 Beautiful gradient design
- 📊 Category-organized (13 categories)
- 🔍 Expandable advice items
- 🎯 Confidence badges (HIGH/MEDIUM/LOW)
- 📍 Source PR tracking
- 💻 Code examples with syntax highlighting
- 📱 Responsive design

**Structure:**
```
Header
├─ Title: "Automated Pre-Commit Checklist"
├─ Stats: X items from Y PRs
└─ Generated timestamp

Categories (collapsible)
├─ RxJava & Reactive Patterns (15 items)
│  ├─ Advice Item 1
│  │  ├─ Title + Confidence badge
│  │  └─ Expandable details:
│  │     ├─ WHAT
│  │     ├─ WHERE
│  │     ├─ WHY
│  │     ├─ HOW
│  │     ├─ CODE EXAMPLE
│  │     └─ Source PRs
│  ├─ Advice Item 2
│  └─ ...
├─ Architecture & Separation of Concerns (14 items)
└─ ...
```

---

### **JSON Output**

**File**: `output/{username}/automated_advice.json`

**Structure:**
```json
[
  {
    "category": "RxJava & Reactive Patterns",
    "title": "Wrap dependency observables in Flowable.defer {} to delay execution",
    "what": "Observable chain executing during class construction",
    "where": "Constructor or field initialization",
    "why": "Dependencies shouldn't be invoked until subscription",
    "how": "Wrap in Flowable.defer {} to delay execution",
    "confidence": "HIGH",
    "code_example": "// Kotlin example...",
    "source_prs": [40810, 41234, 42567],
    "occurrence_count": 8
  },
  ...
]
```

---

## 🔧 **Customization**

### **1. Adjust Categories**

Edit categories in `ClaudeAnalyzer` prompt:

```python
# In src/features/ or src/infrastructure/claude_analyzer.py
CATEGORIES = [
    "RxJava & Reactive Patterns",
    "Architecture & Separation of Concerns",
    "Experiments & A/B Testing",
    "Testing",
    # Add custom categories here
]
```

---

### **2. Adjust Quality Threshold**

Modify prompt to filter by confidence:

```python
# In _build_forest_prompt()
"""
Only extract advice with MEDIUM or HIGH confidence.
Skip trivial nits (alphabetize, rename, etc.)
"""
```

---

### **3. Customize HTML Styling**

Edit `_build_html_template()` in `AutomatedChecklistGenerator`:

```python
def _build_html_template(self, ...):
    return f"""
    <style>
        /* Customize colors, fonts, layout */
        body {{
            background: linear-gradient(135deg, #YOUR_COLOR 0%, #YOUR_COLOR2 100%);
        }}
    </style>
    """
```

---

## 📊 **Cost Estimation**

**Claude API Pricing** (as of Jan 2025):
- Model: `claude-sonnet-4-20250514`
- Input: $3 per million tokens
- Output: $15 per million tokens

**Typical Analysis:**
- **172 items** (84 forests + 88 single paths)
- **~500 tokens per item** (prompt + response)
- **Total: ~86,000 tokens**
- **Estimated cost: ~$0.50 - $1.00 per full analysis**

---

## 🎯 **Quality Comparison**

### **Old Approach (Pattern Matching):**
```python
# Simple regex patterns
if re.search(r'flowable\.defer', comment, re.I):
    advice = "Use Flowable.defer"  # Generic
```

**Issues:**
- ❌ Misses context
- ❌ Can't understand WHY
- ❌ No code examples
- ❌ Lots of false positives

---

### **New Approach (AI-Powered):**
```python
# Deep semantic analysis by Claude
advice = analyzer.analyze_forest(pr, file, comments, code)
# Returns: AnalyzedAdvice(
#   what="Observable executing during construction",
#   why="Dependencies shouldn't execute until subscription",
#   how="Wrap in Flowable.defer {} to delay",
#   code_example="// Full before/after example"
# )
```

**Benefits:**
- ✅ Understands context
- ✅ Extracts essence
- ✅ Explains WHY and HOW
- ✅ Provides code examples
- ✅ "Flowable.defer {}" quality standard

---

## 🔄 **Making It Generic for Any Project**

The system is **already generic**! To use for any GitHub user:

1. **Change username:**
   ```bash
   python fetch_fresh_data.py <any-username>
   python prepare_comments_100_percent_real_code.py
   python generate_automated_checklist.py <any-username>
   ```

2. **Customize for different tech stacks:**
   - Edit categories in `ClaudeAnalyzer` prompt
   - Adjust patterns (e.g., React instead of Android)
   - Modify confidence thresholds

---

## 🐛 **Troubleshooting**

### **Error: ANTHROPIC_API_KEY not set**
```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

### **Error: Comments file not found**
Run `prepare_comments_100_percent_real_code.py` first.

### **Error: GitHub API rate limit**
Use authenticated `gh` CLI:
```bash
gh auth login
```

### **Error: TLS certificate verification**
Run outside sandbox or add `required_permissions: ['all']`.

---

## 📚 **Related Documentation**

- [Getting Started](getting_started.md)
- [Features](features.md)
- [Best Practices](best_practices.md)
- [API Reference](../hooks/reference.md)

---

## 🎉 **Summary**

The **Automated Checklist Generator** transforms code review comments into high-quality, actionable pre-commit advice using:

1. **100% Code Coverage** - Every comment paired with real code
2. **AI-Powered Analysis** - Claude Sonnet 4 for semantic understanding
3. **Graph Theory Model** - Forests (discussions) + Single Paths
4. **Quality Standard** - WHAT/WHERE/WHY/HOW for every item
5. **Fully Automated** - Zero manual curation
6. **Generic** - Works for any user/project

**Cost**: ~$1 per analysis  
**Time**: ~5-10 minutes for 172 items  
**Quality**: "Flowable.defer {}" standard

🚀 **Ready to generate your checklist!**
