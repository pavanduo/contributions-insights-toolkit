# Getting Started

Complete guide to installing and using the Contributions Insights Toolkit.

---

## Installation

### Prerequisites

- **Python 3.9+**
- **GitHub CLI** (`gh`) - [Install guide](https://cli.github.com/)

### Setup

```bash
# 1. Install GitHub CLI and authenticate
brew install gh  # macOS
gh auth login

# 2. Install the toolkit
pip install -e .
```

---

## Quick Start

### One-Command Complete Analysis

```bash
toolkit init owner/repo --period 26W \
  --user alice:2025-06-09 \
  --user bob:2024-08-15 \
  --user charlie:pr=40000 \
  --pr-compare alice,bob,charlie \
  --ranking alice,bob,charlie
```

**What this generates:**
- PR breakdown for each user (quality tiers, metrics)
- Code review analysis (categorized comments)
- PR comparison dashboard
- Multi-engineer ranking
- Home page with navigation

**Output:** `output/index.html` (open in browser)

---

## Step-by-Step Usage

### 1. Fetch Comments

```bash
toolkit fetch --user alice --since 2025-06-09 --repo owner/repo
```

**Output:** `data/alice/raw_comments.json`

### 2. Analyze

```bash
toolkit analyze --user alice
```

**Output:** `data/alice/cleaned_comments.json` (valid/invalid filtered)

### 3. Generate Dashboards

```bash
toolkit pr-breakdown --user alice
toolkit code-review-analysis --user alice
```

**Output:**
- `output/alice/pr_breakdown.html`
- `output/alice/code_review_analysis.html`

### 4. Serve Locally

```bash
toolkit serve
# Opens http://localhost:8000
```

---

## User & Period Formats

### User Specifications

```bash
# From date
--user alice:2025-06-09              # 26W from June 9

# Custom period per user
--user bob:2025-05-13:52W            # 52W from May 13

# From PR number
--user charlie:pr=40000              # 26W from PR #40000
```

### Period Options

- `26W` - 26 weeks (~6 months)
- `52W` - 52 weeks (1 year)
- `6M` - 6 months
- `12M` - 12 months

---

## Configuration

### Custom Filters

Create `config/custom.yaml`:

```yaml
filters:
  ignored_authors:
    - bot-account
    - ci-system
  ignored_patterns:
    - "LGTM"
    - "seems legit"
```

Use with:

```bash
toolkit fetch --user alice --config config/custom.yaml
```

---

## CLI Commands

### `init` - Complete Setup

```bash
toolkit init REPO --period PERIOD \
  --user USER_SPEC [--user ...] \
  --pr-compare USERS \
  --ranking USERS \
  [--jira-compare USERS] \
  [--jira-url URL]
```

### `run` - Re-run from Config

```bash
toolkit run  # Uses .toolkit-config.yaml
```

### `fetch` - Fetch Comments

```bash
toolkit fetch --user USER --since DATE --repo REPO
```

### `analyze` - Filter Comments

```bash
toolkit analyze --user USER [--filter-ai]
```

### `pr-breakdown` - Generate PR Dashboard

```bash
toolkit pr-breakdown --user USER
```

### `code-review-analysis` - Generate Review Dashboard

```bash
toolkit code-review-analysis --user USER
```

### `serve` - Local Server

```bash
toolkit serve [--port 8000]
```

---

## Troubleshooting

### GitHub CLI not authenticated

```bash
gh auth login
```

### No data fetched

Check:
- GitHub CLI authenticated: `gh auth status`
- Repository access: `gh repo view owner/repo`
- Date range has PRs

### Import errors

```bash
pip install -e .  # Reinstall in editable mode
```

---

## Next Steps

- **[Features Guide](docs/guides/features.md)** - Detailed feature documentation
- **[Architecture](docs/guides/architecture.md)** - System design
- **[Quality Docs](docs/)** - SOLID, patterns, clean code

---

**For issues:** [Open a GitHub Issue](https://github.com/pavanduo/contributions-insights-toolkit/issues)
