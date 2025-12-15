# Features Guide

Complete feature reference for the Contributions Insights Toolkit.

---

## 1. 🔀 GitHub PR Analysis

Fetch and analyze PRs with quality tier scoring.

**What it does:**
- Fetches PRs from GitHub by author
- Filters comments (bots, AI, patterns)
- Rates PRs by quality tiers (Diamond to Worst)
- Shows acceptable vs unacceptable PRs
- Interactive PR breakdown dashboard

**Output:** `output/{username}/pr_breakdown.html`

---

## 2. 📚 Code Review Analysis

Categorize code review comments into actionable themes.

**What it does:**
- Master-detail interface for 20+ categories
- Logic, Testing, Performance, Architecture, etc.
- Confidence scoring (HIGH/MEDIUM/LOW)
- Links directly to GitHub comments
- Markdown rendering with syntax highlighting

**Output:** `output/{username}/code_review_analysis.html`

---

## 3. ✅ Personal Pre-Commit Checklist

**AI-powered checklist generation from real code reviews.**

**What it does:**
- Analyzes all code review comments you received
- Extracts recurring patterns and themes
- Generates personalized check rules
- Creates actionable pre-commit checklist
- Based on YOUR actual review history

**How it works:**
1. Fetches all your code review comments
2. Intelligently detects patterns (e.g., "always check null safety")
3. Understands the essence of each comment
4. Groups similar feedback into check rules
5. Generates markdown checklist you can use as pre-commit hooks

**Current Usage:**
```bash
# Run standalone script
python scripts/generate_precommit_checklist.py --user <username>
```

**Output:** `output/{username}_precommit_checklist.md`

**Example Check Rules:**
- "Verify null safety before accessing properties"
- "Add unit tests for new business logic"
- "Check RxJava stream disposal in onDestroy()"
- "Validate edge cases (empty lists, null values)"

**Planned:** Direct `toolkit checklist --user <username>` command (see [roadmap](roadmap.md))

**Value:** Turn past mistakes into future prevention.

---

## 4. 🎫 Jira Integration

Analyze Jira tickets alongside PR metrics.

**What it does:**
- Fetches assigned Jira tickets
- Categorizes (Bugs, Features, Invalid)
- Status tracking (Open, In Progress, Done)
- Priority distribution
- Comparison dashboards across engineers

**Outputs:**
- `output/{username}/jira_tickets.html`
- `output/jira_comparison.html`

---

## 5. 📊 Engineer Comparisons

Compare multiple engineers side-by-side.

**What it does:**
- PR metrics comparison (avg comments/PR)
- Period-based analysis
- Visual performance indicators
- Identify coaching opportunities

**Output:** `output/pr_comparison.html`

---

## 6. 👥 Multi-Engineer Ranking

Ranked leaderboard of code review quality.

**What it does:**
- Ranks engineers by avg comments/PR
- Gradient badges for top performers
- Individual performance cards
- Links to detailed dashboards

**Output:** `output/engineer_ranking.html`

---

## 7. 🏠 Integrated Dashboard

Central navigation hub for all reports.

**What it does:**
- Links to all generated reports
- Quick access to PR breakdowns
- Code review analysis
- Comparisons and rankings

**Output:** `output/index.html`

---

## 8. 🔍 Advanced Filtering

Intelligent comment filtering system.

**Filters:**
- Bot accounts (jenkins, sentry, emerge-tools)
- AI reviewers (Graphite, Copilot)
- Outdated comments (force-push detection)
- Automated patterns ("LGTM", "seems legit")
- Self-comments
- Duplicates

---

## 9. 🛠️ CLI Interface

Flexible command-line tools.

**Commands:**
- `toolkit init` - One-command setup for entire team
- `toolkit run` - Re-run analysis with saved config
- `toolkit fetch` - Fetch PR data
- `toolkit analyze` - Analyze comments
- `toolkit pr-breakdown` - Generate PR breakdown
- `toolkit code-review-analysis` - Generate review analysis
- `toolkit serve` - Launch local server

**Scripts** (standalone):
- `python scripts/generate_precommit_checklist.py` - Generate personal checklist

---

## Usage & Configuration

**Setup & Usage:** See [Getting Started Guide](../../getting_started.md)

**Quality Standards:** See [Documentation Hub](../README.md)

**Future Enhancements:** See [Roadmap](roadmap.md)
