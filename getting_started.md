# Getting Started with Contributions Insights Toolkit

Complete guide to using the toolkit for analyzing code review patterns and engineer contributions.

---

## Table of Contents

1. [Installation](#installation)
2. [Quick Start (One-Command Setup)](#quick-start-one-command-setup)
3. [Step-by-Step Usage](#step-by-step-usage)
4. [User & Period Formats](#user--period-formats)
5. [Configuration](#configuration)
6. [Data Organization](#data-organization)
7. [CLI Commands Reference](#cli-commands-reference)
8. [Complete Workflow Example](#complete-workflow-example)
9. [Filtering Logic](#filtering-logic)
10. [Troubleshooting](#troubleshooting)

---

## Installation

### Prerequisites

- **Python 3.9 or higher**
- **GitHub CLI** (`gh`) installed and authenticated
- **Jira API token** (optional, for Jira features)

### Install GitHub CLI

```bash
# macOS
brew install gh

# Linux
sudo apt install gh

# Authenticate
gh auth login
```

### Install the Toolkit

```bash
cd contributions-insights-toolkit
pip install -e .
```

This installs the `toolkit` command globally.

---

## Quick Start (One-Command Setup)

### Recommended: Complete Analysis Setup

```bash
toolkit init owner/repo --period 26W \
  --user alice:2025-06-09 \
  --user bob:2024-08-15 \
  --user charlie:pr=40000 \
  --pr-compare alice,bob,charlie \
  --jira-compare alice,bob \
  --ranking alice,bob,charlie,david,eve \
  --jira-url https://company.atlassian.net
```

### What This Does

1. ✅ Analyzes each user for 26 weeks from their start point
2. ✅ Generates PR breakdown for each user (quality tiers, metrics)
3. ✅ Generates code review analysis for each user (categorized comments)
4. ✅ Creates PR comparison dashboard (alice, bob, charlie)
5. ✅ Creates Jira comparison dashboard (alice, bob)
6. ✅ Creates multi-engineer ranking (all 5 engineers)
7. ✅ Builds home page linking everything
8. ✅ Saves configuration to `.toolkit-config.yaml`

### Output Structure

```
output/
├── index.html                          # Home page with all links
├── alice/
│   ├── pr_breakdown.html              # Alice's PR analysis
│   └── code_review_analysis.html      # Alice's code review
├── bob/
│   ├── pr_breakdown.html
│   └── code_review_analysis.html
├── charlie/
│   ├── pr_breakdown.html
│   └── code_review_analysis.html
├── pr_comparison.html                 # Compare alice, bob, charlie
├── jira_comparison.html               # Compare Jira tickets (alice, bob)
└── engineer_ranking.html              # Ranking all 5 engineers
```

### Re-run Analysis Anytime

```bash
toolkit run  # Uses saved config from .toolkit-config.yaml
```

---

## Step-by-Step Usage

If you prefer to run commands individually instead of using `toolkit init`:

### 1. Fetch PR Comments

```bash
toolkit fetch --user alice --since 2025-06-09 --repo owner/repo
```

**Output:** `data/alice/raw_comments.json`

### 2. Analyze Comments

```bash
toolkit analyze --user alice
```

**Output:** `data/alice/analyzed_comments.json` (filtered: valid/invalid)

### 3. Generate PR Breakdown

```bash
toolkit pr-breakdown --user alice
```

**Output:** `output/alice/pr_breakdown.html`

**Shows:**
- Total PRs, valid comments, AI reviewed count
- Interactive table with all PRs
- Quality tier badges (Diamond/Gold/Silver/Bronze/Copper)
- Sortable, searchable, filterable

### 4. Generate Code Review Analysis

```bash
toolkit code-review-analysis --user alice
```

**Output:** `output/alice/code_review_analysis.html`

**Shows:**
- Comments categorized into 16 categories
- Master-detail view (click category to see comments)
- Statistics and trends

### 5. Generate Dashboard (Legacy)

```bash
toolkit generate \
  --input data/alice/analyzed_comments.json \
  --user alice \
  --name "Alice Smith" \
  --email "alice@company.com" \
  --pr-count 82
```

**Output:** `output/dashboards/alice.html`

### 6. List All Users

```bash
toolkit list-users
```

Shows all users with data, file sizes, and metadata.

### 7. Serve Locally

```bash
toolkit serve --port 8000
```

Opens `http://localhost:8000` to view dashboards.

---

## User & Period Formats

### User Format Options

1. **`username:start-date`** - Uses repo-level period
   ```bash
   --user alice:2025-06-09
   ```

2. **`username:start-date:period`** - Custom period per user
   ```bash
   --user alice:2025-06-09:52W
   ```

3. **`username:pr=NUMBER`** - Start from specific PR
   ```bash
   --user alice:pr=40000
   ```

4. **`username:pr=NUMBER:period`** - PR-based with custom period
   ```bash
   --user alice:pr=40000:52W
   ```

### Period Options

- `26W` - 26 weeks (~6 months)
- `52W` - 52 weeks (1 year)
- `6M` - 6 months
- `12M` - 12 months

### Example: Mixed Formats

```bash
toolkit init owner/repo --period 26W \
  --user alice:2025-06-09 \           # 26W from June 9
  --user bob:2025-05-13:52W \         # 52W from May 13
  --user charlie:pr=30000 \           # 26W from PR #30000
  --pr-compare alice,bob,charlie
```

---

## Configuration

### Default Configuration

The toolkit uses smart defaults. You can customize via YAML:

```yaml
# config/default.yaml

github:
  repo: "owner/repo"
  since_date: "2025-06-09"

filters:
  ignored_authors:
    - bot-account
    - ci-bot
  ignored_patterns:
    - "seems legit"
    - "LGTM"
  filter_all_ai: false
  filter_empty_graphite: true
```

### Use Custom Config

```bash
toolkit fetch --user alice --config my_config.yaml
```

---

## Data Organization

### User-Specific Folders

All data is organized by user:

```
data/
├── alice/
│   ├── raw_comments.json                # Fetched from GitHub
│   ├── cleaned_comments.json            # Filtered (valid/invalid)
│   ├── analyzed_comments.json           # Legacy format
│   ├── code_review_analysis_data.json   # Categorized (16 categories)
│   ├── jira_tickets.json                # Jira data (optional)
│   └── metadata.json                    # Period, PR count, timestamps
├── bob/
│   └── ...
└── charlie/
    └── ...
```

**Benefits:**
- All user data in one place
- Easy to find/manage
- No filename collisions
- Easy cleanup (just delete folder)
- Supports multiple analyses

---

## CLI Commands Reference

### `init` - Complete Setup (Recommended)

```bash
toolkit init REPO [OPTIONS]

Arguments:
  REPO                 Repository (owner/repo)

Options:
  --period TEXT        Period for all users (26W, 52W, 6M, 12M)
  --user TEXT          User spec (username:date or username:pr=NUM)
  --pr-compare TEXT    Comma-separated users for PR comparison
  --jira-compare TEXT  Comma-separated users for Jira comparison
  --ranking TEXT       Comma-separated users for ranking
  --jira-url TEXT      Jira base URL (e.g., https://company.atlassian.net)
```

### `run` - Re-run from Saved Config

```bash
toolkit run
```

Loads `.toolkit-config.yaml` and re-executes the analysis.

### `fetch` - Fetch PR Comments

```bash
toolkit fetch [OPTIONS]

Options:
  -u, --user TEXT      GitHub username (required)
  -s, --since TEXT     Start date YYYY-MM-DD
  -r, --repo TEXT      Repository (owner/repo)
  --from-pr INT        Start from PR number
  --to-pr INT          End at PR number
  -o, --output TEXT    Output directory (default: data)
```

### `analyze` - Analyze Comments

```bash
toolkit analyze [OPTIONS]

Options:
  -u, --user TEXT      GitHub username (required)
  --filter-ai          Filter all AI reviewers
  --keep-ai            Keep AI reviewers (default)
```

### `pr-breakdown` - Generate PR Breakdown

```bash
toolkit pr-breakdown [OPTIONS]

Options:
  -u, --user TEXT      GitHub username (required)
```

### `code-review-analysis` - Generate Code Review Analysis

```bash
toolkit code-review-analysis [OPTIONS]

Options:
  -u, --user TEXT      GitHub username (required)
```

### `fetch-jira` - Fetch Jira Tickets

```bash
toolkit fetch-jira [OPTIONS]

Options:
  -e, --email TEXT     Jira email (required)
  -t, --token TEXT     Jira API token (required)
  -u, --user TEXT      User to fetch tickets for (required)
  -b, --base-url TEXT  Jira base URL (required)
```

### `list-users` - List All Users

```bash
toolkit list-users
```

Shows all users with data and what files exist.

### `serve` - Serve Dashboards Locally

```bash
toolkit serve [OPTIONS]

Options:
  -p, --port INT       Port (default: 8000)
  -d, --directory TEXT Directory to serve (default: output)
```

---

## Complete Workflow Example

### Real-World Scenario

Analyze a team of 3 engineers over 6 months:

```bash
# 1. Complete setup with one command
toolkit init company/repo --period 26W \
  --user alice:2025-06-09 \
  --user bob:2025-05-15 \
  --user charlie:2025-04-01 \
  --pr-compare alice,bob,charlie \
  --jira-compare alice,bob \
  --ranking alice,bob,charlie \
  --jira-url https://company.atlassian.net

# 2. View dashboards
toolkit serve

# 3. Re-run after a month (fresh data)
toolkit run
```

### Step-by-Step Equivalent

If you prefer manual control:

```bash
# Fetch data for each user
toolkit fetch --user alice --since 2025-06-09 --repo company/repo
toolkit fetch --user bob --since 2025-05-15 --repo company/repo
toolkit fetch --user charlie --since 2025-04-01 --repo company/repo

# Analyze each user
toolkit analyze --user alice
toolkit analyze --user bob
toolkit analyze --user charlie

# Generate PR breakdowns
toolkit pr-breakdown --user alice
toolkit pr-breakdown --user bob
toolkit pr-breakdown --user charlie

# Generate code review analysis
toolkit code-review-analysis --user alice
toolkit code-review-analysis --user bob
toolkit code-review-analysis --user charlie

# Generate comparisons
toolkit pr-comparison --users alice,bob,charlie
toolkit multi-engineer-ranking --users alice,bob,charlie

# Serve
toolkit serve
```

---

## Filtering Logic

### Bot Filtering

By default, these bot accounts are filtered:
- `bot` (any account with "bot" in name)
- `jenkins`, `ci-bot` (CI/CD)
- `dependabot`, `renovate` (Dependency bots)

Customize in `config/default.yaml`:

```yaml
filters:
  ignored_authors:
    - your-bot-account
    - ci-system
```

### AI Reviewer Handling

- **Graphite**: Technical reviews kept by default, empty comments filtered
- **Copilot**: Kept by default
- Use `--filter-ai` to remove ALL AI reviewers

### Automated Pattern Filtering

Comments matching these patterns are filtered:
- "seems legit"
- "LGTM"
- "risk assessment changed"
- "removing myself"
- "i'll unassign"

Customize in `config/default.yaml`:

```yaml
filters:
  ignored_patterns:
    - "your pattern here"
    - "another pattern"
```

---

## Troubleshooting

### GitHub CLI Not Authenticated

```bash
gh auth login
```

Follow the prompts to authenticate.

### Jira API Token

Generate at: [Atlassian API Tokens](https://id.atlassian.com/manage-profile/security/api-tokens)

### Import Errors

Make sure you installed with `-e` flag:

```bash
pip install -e .
```

### No Data Fetched

Check:
1. GitHub CLI is authenticated (`gh auth status`)
2. Repository access (`gh repo view owner/repo`)
3. Date range has PRs (`--since` not too recent)

### Rate Limiting

GitHub API has rate limits. If you hit them:
- Wait 1 hour for reset
- Use personal access token with higher limits
- Reduce date range

---

## Next Steps

1. **Explore Documentation**: [docs/README.md](docs/README.md)
2. **Learn Features**: [docs/guides/features.md](docs/guides/features.md)
3. **Understand Architecture**: [docs/guides/architecture.md](docs/guides/architecture.md)
4. **Quality Standards**: [docs/quality/](docs/quality/)

---

**Happy Analyzing!** 🚀

For issues or questions, please open a [GitHub Issue](https://github.com/pavanduo/contributions-insights-toolkit/issues).
