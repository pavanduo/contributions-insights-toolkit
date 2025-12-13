# Contributions Insights Toolkit

[![Code Quality](https://img.shields.io/badge/Code%20Quality-100%25-brightgreen?style=flat-square&logo=checkmarx)](docs/quality/100_PERCENT_ACHIEVEMENT.md)
[![CI/CD](https://github.com/pavanduo/contributions-insights-toolkit/workflows/Quality%20Check/badge.svg)](https://github.com/pavanduo/contributions-insights-toolkit/actions)
[![Tests](https://img.shields.io/badge/Tests-141%20passing-brightgreen?style=flat-square&logo=pytest)](tests/)
[![SOLID](https://img.shields.io/badge/SOLID-5%2F5-brightgreen?style=flat-square&logo=solid)](docs/quality/SOLID_PRINCIPLES_GUIDE.md)
[![Patterns](https://img.shields.io/badge/GoF%20Patterns-11-blue?style=flat-square&logo=patternslib)](docs/quality/DESIGN_PATTERNS_COVERAGE.md)
[![File Compliance](https://img.shields.io/badge/Files-100%25%20%E2%89%A4100L-brightgreen?style=flat-square)](docs/quality/PRE_COMMIT_CHECKLIST.md)
[![Method Compliance](https://img.shields.io/badge/Methods-100%25%20%E2%89%A415L-brightgreen?style=flat-square)](docs/quality/PRE_COMMIT_CHECKLIST.md)
[![License](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=flat-square&logo=python)](requirements.txt)

A comprehensive Python toolkit for analyzing engineering contributions across GitHub PRs, code reviews, Jira tickets, and generating actionable insights to track and improve engineering quality.

**Perfect for any engineer to analyze their work and growth!**

## Features

- 📊 **Fetch PR Comments**: Get all comments from GitHub PRs (reviews, inline, general)
- 🔍 **Smart Filtering**: Filter bot comments, automated patterns, and AI reviewers
- 📈 **Analytics**: Calculate metrics like comments/PR, reviewer stats, trends
- 🎨 **HTML Dashboards**: Generate beautiful interactive dashboards
- 🎫 **Jira Integration**: Fetch and analyze Jira tickets
- ⚙️ **Configurable**: YAML configuration for custom filtering rules
- 🖥️ **CLI Interface**: Easy command-line interface for all operations

## Documentation

📚 **[Complete Documentation](docs/)** - Comprehensive guides, patterns, and quality reports

**Quick Links:**
- **[100% Achievement](docs/quality/100_PERCENT_ACHIEVEMENT.md)** ⭐ - Architecture, techniques, and perfection
- **[SOLID Principles](docs/quality/SOLID_PRINCIPLES_GUIDE.md)** - All 5 principles with examples
- **[Design Patterns](docs/quality/DESIGN_PATTERNS_COVERAGE.md)** - 11 GoF patterns explained
- **[Code Quality Metrics](docs/quality/CODE_QUALITY_METRICS.md)** - DRY, SLAP, Cohesion, Coupling
- **[Pre-Commit Checklist](docs/quality/PRE_COMMIT_CHECKLIST.md)** - 16 automated checks
- **[Clean Code Adherence](docs/quality/CLEAN_CODE_ADHERENCE.md)** - Chapter-by-chapter analysis
- **[Features Guide](docs/guides/features.md)** - Detailed feature documentation
- **[Architecture](docs/guides/architecture.md)** - System design and structure

**What Makes This Special:**
- ✅ **100% Code Quality** - All metrics at perfection
- ✅ **Zero Technical Debt** - All files ≤100 lines, all methods ≤15 lines
- ✅ **16 Automated Checks** - SOLID, SLAP, GoF, DRY, Cohesion, Coupling
- ✅ **11 GoF Patterns** - Factory, Facade, Strategy, Chain, Builder, etc.
- ✅ **CI/CD Pipeline** - Automated quality checks on every push
- ✅ **Production-Ready** - Battle-tested, fully documented
- ✅ **Educational** - Textbook examples of software engineering excellence

## Quality Assurance

### Automated Quality Checks

Every commit is automatically validated through:

- **16 Quality Checks** - File size, method size, SOLID, SLAP, GoF patterns, DRY, names, cohesion, coupling
- **141 Unit Tests** - Comprehensive test coverage
- **GitHub Actions CI/CD** - Runs on every push and pull request
- **Merge Protection** - PRs blocked if quality < 100%

### Run Quality Checks Locally

```bash
# Run pre-commit checklist (all 16 checks)
python3 .pre-commit-checklist.py

# Run tests with coverage
pytest tests/ -v --cov=src --cov-report=html
```

### Quality Metrics

| Metric | Score | Status |
|--------|-------|--------|
| **Overall Quality** | 100.0% | ✅ PERFECT |
| **File Compliance** | 100.0% | ✅ 78/78 files ≤ 100 lines |
| **Method Compliance** | 100.0% | ✅ 230/230 methods ≤ 15 lines |
| **SOLID Principles** | 100.0% | ✅ All 5 principles |
| **GoF Patterns** | 100.0% | ✅ 11 patterns implemented |
| **Tests** | 100.0% | ✅ 141/141 passing |
| **Code Duplication** | 0% | ✅ Zero duplicates |

## Installation

### Prerequisites

- Python 3.9 or higher
- GitHub CLI (`gh`) installed and authenticated
- Jira API token (for Jira features)

### Install from source

```bash
cd contributions-insights-toolkit
pip install -e .
```

This will install the `contributions-insights` command (alias: `cit`) globally.


- Python 3.9 or higher
- GitHub CLI (`gh`) installed and authenticated
- Jira API token (for Jira features)

### Install from source

```bash
cd contributions-insights-toolkit
pip install -e .
```

This will install the `contributions-insights` command (alias: `cit`) globally.


## Quick Start

### 🚀 One-Command Complete Setup (Recommended)

The fastest way to analyze multiple engineers with comprehensive dashboards:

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

**What this does:**
- ✅ Analyzes each user for the specified period (26 weeks)
- ✅ Generates PR breakdown for each user
- ✅ Generates code review analysis for each user  
- ✅ Creates PR comparison dashboard
- ✅ Creates Jira comparison dashboard
- ✅ Creates multi-engineer ranking
- ✅ Generates home page with all links
- ✅ Saves configuration to `.toolkit-config.yaml`

**Period format:**
- `26W` - 26 weeks from start date
- `52W` - 52 weeks (1 year)  
- `12M` - 12 months

**User format:**
- `username:2025-06-09` - Start from specific date
- `username:pr=40000` - Start from PR number
- `username:2025-06-09:52W` - Custom period per user (optional)

**Example output:**
```
output/
├── index.html                        # Home page with all links
├── alice/
│   ├── pr_breakdown.html            # Alice's PR analysis
│   └── code_review_analysis.html    # Alice's code review
├── bob/
│   ├── pr_breakdown.html
│   └── code_review_analysis.html
├── pr_comparison.html               # Compare Alice, Bob, Charlie
├── jira_comparison.html             # Compare Jira tickets
└── multi_engineer_comparison.html   # Ranking dashboard
```

**Re-run analysis anytime:**
```bash
toolkit run  # Uses saved config from .toolkit-config.yaml
```

---

### Step-by-Step Usage

If you prefer to run commands individually:


### 1. Fetch PR Comments

```bash
cit fetch --user alice --since 2025-06-09
```

Fetches all PR comments and saves to `data/alice/raw_comments.json` with metadata.

### 2. Analyze Comments

```bash
cit analyze --user alice
```

Filters comments (bots, patterns) and saves to `data/alice/analyzed_comments.json`.

### 3. Generate Code Review Analysis

```bash
cit code-review-analysis --user alice
```

Categorizes comments into 16 categories and saves to `data/alice/code_review_analysis_data.json`.

### 4. Generate Dashboard

```bash
cit generate \
  --input data/alice/analyzed_comments.json \
  --user alice \
  --name "Alice Smith" \
  --email "alice@company.com" \
  --pr-count 82
```

Generates interactive HTML dashboard at `output/dashboards/alice.html`.

### 5. Generate PR Breakdown

```bash
cit pr-breakdown --user alice
```

Generates PR-by-PR breakdown dashboard with stats at `output/dashboards/pr_breakdown_alice.html`. Shows:
- Total PRs, Valid comments, AI Reviewed count
- Interactive table with all PRs
- High/Medium activity badges
- Sortable, searchable, filterable

### 6. List All Users

```bash
cit list-users
```

Shows all users with data, file sizes, and metadata.

### 7. Serve Locally

```bash
cit serve --port 8000
```

Opens a local web server at `http://localhost:8000` to view dashboards.

## Configuration

Edit `config/default.yaml` to customize:

```yaml
# GitHub settings
github:
  repo: "duolingo/duolingo-android"
  since_date: "2025-06-09"

# Filtering settings
filters:
  ignored_authors:
    - duolingo
    - duolingo-jenkins
  ignored_patterns:
    - "seems legit"
    - "risk assessment changed"
  filter_all_ai: false
  filter_empty_graphite: true
```

## CLI Commands

### `fetch` - Fetch PR Comments

```bash
contributions-insights fetch [OPTIONS]
# Or use short alias:
cit fetch [OPTIONS]

Options:
  -u, --user TEXT      GitHub username (required)
  -s, --since TEXT     Start date YYYY-MM-DD
  -r, --repo TEXT      Repository (owner/repo)
  -o, --output TEXT    Output directory (default: data)
  -c, --config TEXT    Config file path
```

### `analyze` - Analyze Comments

```bash
cit analyze [OPTIONS]

Options:
  -i, --input TEXT     Input JSON file (required)
  -o, --output TEXT    Output directory (default: output)
  --filter-ai          Filter all AI reviewers
  --keep-ai            Keep AI reviewers (default)
  -c, --config TEXT    Config file path
```

### `generate` - Generate Dashboard

```bash
cit generate [OPTIONS]

Options:
  -i, --input TEXT     Input JSON file (required)
  -u, --user TEXT      GitHub username (required)
  -n, --name TEXT      Full name (required)
  -e, --email TEXT     Email address (required)
  -p, --pr-count INT   Number of PRs (required)
  -o, --output TEXT    Output directory (default: output)
```

### `fetch-jira` - Fetch Jira Tickets

```bash
cit fetch-jira [OPTIONS]

Options:
  -e, --email TEXT     Jira email (required)
  -t, --token TEXT     Jira API token (required)
  -u, --user TEXT      User email to fetch for (required)
  -o, --output TEXT    Output directory (default: data)
  -c, --config TEXT    Config file path
```

### `serve` - Serve Dashboards

```bash
cit serve [OPTIONS]

Options:
  -p, --port INT       Port to serve on (default: 8000)
  -d, --directory TEXT Directory to serve (default: output)
```

## Data Organization

### User-Specific Folders

All data is organized by user in dedicated folders:

```
data/
├── alice/
│   ├── raw_comments.json                # Fetched from GitHub
│   ├── analyzed_comments.json           # Filtered (valid/invalid)
│   ├── code_review_analysis_data.json   # Categorized comments
│   ├── case_study.json                  # Case study analysis
│   ├── jira_tickets.json                # Jira data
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
- Easy cleanup (delete folder)
- Support multiple analyses

### List All Users

```bash
cit list-users
```

Shows all users with data and what files exist for each.

## Project Structure

```
contributions-insights-toolkit/
├── src/
│   ├── fetchers/              # Data fetchers
│   │   ├── github_fetcher.py  # GitHub PR/comment fetcher
│   │   └── jira_fetcher.py    # Jira ticket fetcher
│   ├── analyzers/             # Analysis modules
│   │   └── comment_analyzer.py # Comment filtering & categorization
│   ├── generators/            # Report generators
│   │   └── html_generator.py  # HTML dashboard generator
│   ├── utils/                 # Utilities
│   └── cli.py                 # CLI interface
├── templates/                 # HTML templates (future)
├── static/                    # CSS, JS assets (future)
├── config/                    # Configuration files
│   └── default.yaml          # Default config
├── data/                      # Cached data (gitignored)
├── output/                    # Generated reports (gitignored)
├── requirements.txt           # Python dependencies
├── setup.py                   # Package setup
└── README.md                  # This file
```

## Examples

### Complete Workflow

```bash
# 1. Fetch PR comments
cit fetch --user alice --since 2025-06-09

# 2. Analyze (keep AI reviews)
cit analyze \
  --input data/alice_comments.json \
  --keep-ai

# 3. Generate dashboard
cit generate \
  --input output/analyzed_comments.json \
  --user alice \
  --name "Alice Smith" \
  --email "alice@company.com" \
  --pr-count 50

# 4. Serve locally
cit serve
# Visit http://localhost:8000/comments_alice.html
```

### Filter All AI Reviewers

```bash
pr-analysis analyze \
  --input data/<username>_comments.json \
  --filter-ai  # Remove Graphite, Copilot, etc.
```

### Use Custom Config

```bash
pr-analysis fetch \
  --user <username> \
  --config my_config.yaml
```

## Filtering Logic

### Bot Filtering

By default, these bot accounts are filtered:
- `duolingo` (CI/CD)
- `duolingo-jenkins` (Build bot)
- `duolingo-wiz[bot]` (Security)
- `sentry` (Error tracking)
- `emerge-tools` (Analytics)

### AI Reviewer Handling

- **Graphite**: Technical reviews kept by default, empty comments filtered
- **Copilot**: Kept by default
- Use `--filter-ai` flag to remove ALL AI reviewers

### Automated Pattern Filtering

Comments matching these patterns are filtered:
- "seems legit"
- "risk assessment changed"
- "removing myself"
- "i'll unassign"
- etc.

## Development

### Running Tests

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/
```

### Adding New Features

1. **New Fetcher**: Add to `src/fetchers/`
2. **New Analyzer**: Add to `src/analyzers/`
3. **New Generator**: Add to `src/generators/`
4. **New CLI Command**: Add to `src/cli.py`

## License

MIT License

## Author

Duolingo Engineering Team

## Contributing

Contributions welcome! Please:
1. Fork the repo
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Troubleshooting

### GitHub CLI not authenticated

```bash
gh auth login
```

### Jira API token

Generate at: https://id.atlassian.com/manage-profile/security/api-tokens

### Import errors

Make sure you installed with `-e` flag:
```bash
pip install -e .
```

## Roadmap

- [ ] PDF export
- [ ] Enhanced charts (Chart.js/Plotly)
- [ ] Web UI (Flask/FastAPI)
- [ ] Database caching (SQLite)
- [ ] Multi-user support
- [ ] Trend analysis over time
- [ ] AI-powered insights

## Support

For issues or questions, please open a GitHub issue.

