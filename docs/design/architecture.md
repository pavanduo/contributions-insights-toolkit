# Contributions Insights Toolkit - Architecture

## Data Pipeline

The toolkit maintains **three separate datasets** for different purposes:

### 1. Raw Comments (all fetched from GitHub)
- **File**: `data/{username}/raw_comments.json`
- **Purpose**: Complete unfiltered data from GitHub API
- **Usage**: Internal - used by analyzers for filtering
- **Includes**: Everything fetched from GitHub (all reviews, all comments)

### 2. Cleaned Comments (valid after filtering)
- **File**: `data/{username}/cleaned_comments.json`
- **Purpose**: Learning dataset for coding standards guide
- **Usage**: `cit coding-standards --user {username}`
- **Filters Applied**:
  - ❌ Empty reviews (no body)
  - ❌ Duplicate comments
- **Keeps**:
  - ✅ Self-comments (your own reflections)
  - ✅ Bot comments (Graphite, Copilot technical feedback)
  - ✅ All human feedback
- **Rationale**: Learn from ALL feedback, including your own insights and AI suggestions

### 3. Analyzed Valid Comments (categorized by topic)
- **File**: `data/{username}/analyzed_comments.json` → `valid` array
- **Purpose**: PR quality metrics and rankings
- **Usage**: `cit pr-listing --user {username}`
- **Filters Applied**:
  - ❌ Empty reviews
  - ❌ Duplicate comments
  - ❌ Self-comments (not external feedback)
  - ❌ Meta-comment bots (company-specific bots, jenkins, etc.)
  - ❌ Outdated AI comments (on deleted commits)
  - ❌ Automated patterns ("seems legit", "removing myself", etc.)
- **Keeps**:
  - ✅ Human code review feedback
  - ✅ Valuable AI technical feedback (Graphite, Copilot)
- **Rationale**: Measure quality based on external, actionable feedback only

## Feature Matrix

| Feature | Dataset | Count | Use Case |
|---------|---------|-------|----------|
| **PR Breakdown** | Analyzed Valid | N | Quality metrics, rankings, acceptable/unacceptable % |
| **Code Review Analysis** | Cleaned | N | Master-detail view, categorization, learning |
| **Personal Pre-Commit Checklist** | Cleaned | N | AI-powered pattern extraction, check rule generation |
| **Jira Integration** | Jira API | N | Tickets, priorities, status tracking |
| **Engineer Comparisons** | Analyzed Valid | N | Side-by-side metrics, performance indicators |
| **Multi-Engineer Ranking** | Analyzed Valid | N | Leaderboard, quality scores |
| **Internal Processing** | Raw | N | Analyzer input, filtering source |

## CLI Commands

```bash
# Fetch all PRs and comments
cit fetch --user {username} --since 2025-06-09

# Analyze and filter comments (creates analyzed_comments.json)
cit analyze --user {username}

# Generate PR quality breakdown (uses analyzed valid)
cit pr-listing --user {username}

# Generate coding standards guide (uses cleaned)
cit coding-standards --user {username}
```

## Why Three Datasets?

**Scenario**: A PR has multiple comments:
- 1 from you (self-comment)
- 2 from Graphite (1 on existing code, 1 on deleted commit)
- 1 from Copilot (technical feedback)
- 4 from human reviewers
- 1 empty review (no body)
- 1 duplicate

**Raw (10)**: All 10 stored for internal processing

**Cleaned (8)**: Remove empty + duplicate comments
- Used for Code Review Analysis: Categorize all feedback
- Used for Personal Pre-Commit Checklist: Extract patterns from all feedback
- Your self-reflection + AI + humans = comprehensive learning

**Analyzed Valid (5)**: Additional filters:
- Remove self-comment (1)
- Remove outdated AI (1 Graphite on deleted commit)
- Keep 1 Graphite + 1 Copilot (valuable AI) + 4 humans = 6 external feedback

**Result**:
- PR Quality: 6 valid comments (measures external feedback quality)
- Coding Guide: 8 cleaned comments (learns from all insights)

## Project Structure

```
contributions-insights-toolkit/
├── README.md                    ← Main entry point
├── .toolkit-config.yaml         ← Saved configuration (from 'toolkit init')
├── docs/                        ← Documentation
│   ├── README.md               ← Documentation hub
│   ├── quality/                ← Quality reports
│   │   ├── 01_100_percent_achievement.md
│   │   ├── 00_all_concepts_achieved.md
│   │   ├── 01_solid_principles_coverage.md
│   │   ├── 02_clean_code_adherence.md
│   │   ├── 04_design_patterns_coverage.md
│   │   ├── 05_implementation_patterns_coverage.md
│   │   ├── 06_class_cohesion.md
│   │   ├── 07_beyond_solid.md
│   │   ├── 08_100_percent_achievement.md
│   │   └── 09_pre_commit_checklist.md
│   └── guides/                 ← User guides
│       ├── features.md
│       ├── architecture.md (this file)
│       ├── features_to_files_mapping.md
│       └── roadmap.md
├── src/                        ← Source code (81 files, all ≤100 lines)
│   ├── cli/                    ← CLI commands
│   ├── services/               ← Business logic orchestration
│   ├── fetchers/               ← GitHub/Jira data fetching
│   ├── analyzers/              ← Comment analysis & categorization
│   ├── generators/             ← HTML dashboard generation
│   ├── filters/                ← Comment filtering (Chain of Responsibility)
│   ├── storage/                ← Data persistence (Repository Pattern)
│   ├── domain/models/          ← Value Objects (Pydantic)
│   ├── config/                 ← Configuration & constants
│   └── exceptions.py           ← Custom exception hierarchy
├── tests/                      ← Tests (141 tests, 100% pass rate)
│   ├── unit/                   ← Unit tests
│   └── integration/            ← Integration tests
├── scripts/                    ← Utility scripts (organized by feature)
│   ├── pre_checks/             ← Pre-commit checklist scripts
│   │   ├── install_private_hook.sh
│   │   └── uninstall_private_hook.sh
│   └── deprecated/             ← Old scripts (not used)
├── config/                     ← YAML configurations
│   └── default.yaml
├── data/                       ← Per-user data storage
│   └── {username}/
│       ├── raw_comments.json        # All comments from GitHub
│       ├── cleaned_comments.json    # Valid after basic filtering
│       ├── analyzed_comments.json   # Categorized by topic
│       └── extracted_check_rules.json  # Structured check rules
└── output/                     ← Generated reports
    ├── index.html              # Home dashboard
    ├── dashboards/             # PR quality breakdowns
    │   ├── pr_breakdown_{username}.html
    │   ├── comparison_{user1}_vs_{user2}.html
    │   ├── multi_engineer_comparison.html
    │   └── ranking.html
    ├── analysis/               # Code review analysis (master-detail)
    │   └── {username}_code_review_analysis.html
    └── {username}_precommit_checklist.md  # Generated check rules
```

## Key Principles

1. **Decoupled Features**: PR quality and coding standards are independent
2. **Purpose-Driven Filtering**: Each dataset has a specific use case
3. **No Data Loss**: Raw data preserved for future analysis
4. **Transparent Processing**: Clear documentation of what's filtered at each stage

