# Getting Started

Complete guide to setting up and using the Contributions Insights Toolkit.

---

## Table of Contents

1. [Setup](#setup)
2. [Quick Start](#quick-start)
3. [Feature 1: PR Breakdown Analysis](#feature-1-pr-breakdown-analysis)
4. [Feature 2: Code Review Analysis](#feature-2-code-review-analysis)
5. [Feature 3: Engineer Comparisons](#feature-3-engineer-comparisons)
6. [Feature 4: Multi-Engineer Ranking](#feature-4-multi-engineer-ranking)
7. [Feature 5: Jira Integration](#feature-5-jira-integration)
8. [Feature 6: Check Rules Generation](#feature-6-check-rules-generation)
9. [Advanced: User & Period Formats](#advanced-user--period-formats)
10. [Advanced: Configuration](#advanced-configuration)
11. [Troubleshooting](#troubleshooting)
12. [Next Steps](#next-steps)

---

## Setup

### 1. Install Prerequisites

**GitHub CLI:**

```bash
# macOS
brew install gh

# Linux
sudo apt install gh

# Windows
winget install GitHub.cli
```

**Authenticate:**

```bash
gh auth login
```

### 2. Install Toolkit

```bash
cd contributions-insights-toolkit
pip install -e .
```

**Verify installation:**

```bash
toolkit --help
```

---

## Quick Start

### One-Command Complete Analysis

The fastest way to analyze your entire team:

```bash
toolkit init owner/repo --period 26W \
  --user user1:2025-06-09 \
  --user user2:2024-08-15 \
  --user user3:pr=40000 \
  ... \
  --user userN:2023-01-01 \
  --pr-compare user1,user2,user3 \
  --jira-compare user1,user2 \
  --ranking user1,user2,user3,...,userN
```

**What you get:**
- PR breakdown for each user
- Code review analysis for each user
- PR comparison dashboard
- Jira comparison dashboard
- Multi-engineer ranking
- Home page with navigation

**View results:**

```bash
toolkit serve
# Opens http://localhost:8000
```

**Re-run anytime:**

```bash
toolkit run  # Uses saved config
```

---

## Feature 1: PR Breakdown Analysis

**Analyze PR quality with tier-based scoring.**

### What It Shows

- Total PRs analyzed
- Valid comments count
- Quality tier distribution (Diamond/Gold/Silver/Bronze/Copper)
- PR-by-PR breakdown with comment counts
- Interactive filtering and sorting

### How to Generate

```bash
# Fetch data
toolkit fetch --user user1 --since 2025-06-09 --repo owner/repo

# Generate breakdown
toolkit pr-breakdown --user user1
```

**Output:** `output/user1/pr_breakdown.html`

### Quality Tiers

- **Diamond** (0 comments) - Perfect PR
- **Gold** (1-2 comments) - Excellent
- **Silver** (3-5 comments) - Good
- **Bronze** (6-10 comments) - Acceptable
- **Copper** (11+ comments) - Needs improvement

**→ Deep dive:** [docs/guides/features.md#pr-breakdown](docs/guides/features.md)

---

## Feature 2: Code Review Analysis

**Categorize comments to identify patterns and areas for improvement.**

### What It Shows

- Comments categorized into 16 categories:
  - Testing, Naming, Code Style, Error Handling
  - Performance, Security, Documentation, etc.
- Master-detail view (click category to see comments)
- Statistics per category
- Reviewer breakdown

### How to Generate

```bash
# Analyze comments
toolkit analyze --user user1

# Generate analysis
toolkit code-review-analysis --user user1
```

**Output:** `output/user1/code_review_analysis.html`

### Use Case

Identify your most common review feedback to improve before committing.

**→ Deep dive:** [docs/guides/features.md#code-review-analysis](docs/guides/features.md)

---

## Feature 3: Engineer Comparisons

**Compare multiple engineers side-by-side.**

### What It Shows

- Average comments/PR for each engineer
- Total PRs and valid comments
- Period analyzed
- Side-by-side comparison table
- Visual indicators for best/worst performers

### How to Generate

```bash
toolkit init owner/repo --period 26W \
  --user user1:2025-06-09 \
  --user user2:2024-08-15 \
  --user user3:2023-01-01 \
  --pr-compare user1,user2,user3
```

**Output:** `output/pr_comparison.html`

### Use Case

Benchmark performance across team members, identify coaching opportunities.

**→ Deep dive:** [docs/guides/features.md#engineer-comparisons](docs/guides/features.md)

---

## Feature 4: Multi-Engineer Ranking

**Rank engineers by code review quality.**

### What It Shows

- Ranked list of all engineers
- Gradient badges (top performers highlighted)
- Individual cards with:
  - Rank and average comments/PR
  - Total PRs analyzed
  - Analysis period
  - Links to individual dashboards

### How to Generate

```bash
toolkit init owner/repo --period 26W \
  --user user1:2025-06-09 \
  --user user2:2024-08-15 \
  ... \
  --user userN:2023-01-01 \
  --ranking user1,user2,...,userN
```

**Output:** `output/engineer_ranking.html`

### Use Case

Team-wide visibility, gamification, performance tracking.

**→ Deep dive:** [docs/guides/features.md#multi-engineer-ranking](docs/guides/features.md)

---

## Feature 5: Jira Integration

**Analyze Jira tickets alongside PR metrics.**

### What It Shows

- Open vs closed ticket counts
- Bugs vs features breakdown
- Priority distribution
- Ticket age analysis
- Comparative view across engineers

### How to Generate

```bash
toolkit init owner/repo --period 26W \
  --user user1:2025-06-09 \
  --user user2:2024-08-15 \
  --jira-compare user1,user2 \
  --jira-url https://company.atlassian.net
```

**Jira API Token:** Generate at [Atlassian API Tokens](https://id.atlassian.com/manage-profile/security/api-tokens)

**Output:** `output/jira_comparison.html`

### Use Case

Correlate PR quality with ticket load, identify bottlenecks.

**→ Deep dive:** [docs/guides/features.md#jira-integration](docs/guides/features.md)

---

## Feature 6: Check Rules Generation

**Generate personalized pre-commit checklists from real code review comments.**

### What It Shows

- Actionable check rules extracted from review patterns
- Categorized by topic (Testing, Experiments, RxJava, etc.)
- Occurrence counts and reviewer names
- Example snippets from actual comments

### How to Generate

```bash
# Automatically generated during toolkit init
toolkit init owner/repo --user user1:2025-06-09

# Or generate manually
python3 scripts/generate_checklist.py user1
```

**Output:** `output/user1_precommit_checklist.md`

### Use Case

Apply lessons from past reviews as a pre-commit checklist for future work.

**Example output:** Actionable check rules categorized by topic (Testing, Experiments, RxJava, etc.)

---

## Advanced: User & Period Formats

### User Specifications

**Date-based:**

```bash
--user user1:2025-06-09              # Uses repo-level period
--user user2:2025-05-13:52W          # Custom period (52 weeks)
```

**PR-based:**

```bash
--user user3:pr=40000                # 26W starting from PR #40000
--user user4:pr=35000:52W            # 52W from PR #35000
```

### Period Options

- `26W` - 26 weeks (~6 months)
- `52W` - 52 weeks (1 year)
- `6M` - 6 months
- `12M` - 12 months

### Example: Mixed Formats

```bash
toolkit init owner/repo --period 26W \
  --user alice:2025-06-09 \           # Date-based
  --user bob:2024-08-15:52W \         # Custom period
  --user charlie:pr=40000 \           # PR-based
  --pr-compare alice,bob,charlie
```

---

## Advanced: Configuration

### Custom Filtering

Create `config/custom.yaml`:

```yaml
filters:
  ignored_authors:
    - bot-account
    - ci-system
  ignored_patterns:
    - "LGTM"
    - "seems legit"
  filter_all_ai: false
```

**Use:**

```bash
toolkit fetch --user user1 --config config/custom.yaml
```

### Saved Configuration

After running `toolkit init`, config is saved to `.toolkit-config.yaml`:

```bash
# Re-run with fresh data
toolkit run
```

---

## Troubleshooting

### GitHub CLI not authenticated

```bash
gh auth login
```

Verify:

```bash
gh auth status
```

### No data fetched

**Check:**
1. GitHub CLI authenticated
2. Repository access: `gh repo view owner/repo`
3. Date range has PRs (not too recent)

### Import errors

```bash
pip install -e .  # Reinstall in editable mode
```

### Rate limiting

GitHub API has limits. If you hit them:
- Wait 1 hour for reset
- Use personal access token
- Reduce date range

---

## Next Steps

### 🚀 For Using the Toolkit

**Explore All Features:**
- **[Complete Features Guide](docs/guides/features.md)** - Detailed screenshots, advanced use cases, configuration options

**Best Practices:**
- **[Maintenance Guide](docs/guides/best_practices.md)** - How to maintain 100% quality when making changes

---

### 🏗️ For Understanding the Design

**Architecture Overview:**
- **[System Architecture](docs/guides/architecture.md)** - Layered architecture, module structure, data flow
- **[High-Level Design (HLD)](docs/guides/hld.md)** - Components, layers, technology stack
- **[Low-Level Design (LLD)](docs/guides/lld.md)** - Class diagrams, sequences, algorithms

---

### 🎓 For Learning Quality Standards

**[Documentation Hub](docs/)** - Complete quality documentation organized by learning progression:

**🏗️ Foundation** (Core Principles)
- [SOLID Principles](docs/quality/01_solid_principles_coverage.md) - 5 fundamental OOP principles
- [Clean Code](docs/quality/02_clean_code_adherence.md) - Uncle Bob's 17 chapters

**🎨 Building Up** (Patterns & Techniques)
- [Design Patterns](docs/quality/03_design_patterns_coverage.md) - 11 GoF patterns
- [Implementation Patterns](docs/quality/04_implementation_patterns_coverage.md) - 28 Kent Beck patterns

**🎓 Mastery** (Advanced Concepts)
- [Class Cohesion](docs/quality/05_class_cohesion.md) - 100% cohesion analysis
- [Beyond SOLID](docs/quality/06_beyond_solid.md) - DRY, SLAP, Complexity

**🛡️ Verification** (Enforcement)
- [Pre-Commit Checklist](docs/quality/07_pre_commit_checklist.md) - 11 automated checks

**🏆 Achievements** (What We Accomplished)
- [Journey to 100%](docs/quality/08_journey_to_100_percent.md) - How we achieved perfection
- [All Concepts](docs/quality/09_all_concepts_achieved.md) - Master list of 51 concepts
- [Industry Ranking](docs/quality/10_industry_ranking.md) - S-Tier (Top 0.1%)

**Quick Links:**
- **Start Learning:** [SOLID Principles](docs/quality/01_solid_principles_coverage.md)
- **See All Concepts:** [All Concepts Achieved](docs/quality/09_all_concepts_achieved.md)
- **Understand Ranking:** [Industry Ranking](docs/quality/10_industry_ranking.md)

---

**Need help?** [Open a GitHub Issue](https://github.com/pavanduo/contributions-insights-toolkit/issues)
