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
- **Usage**: `cit pr-breakdown --user {username}`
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
| **Coding Standards Guide** | Cleaned | N | Learning, categorization, improvement areas |
| **Internal Processing** | Raw | N | Analyzer input, filtering source |

## CLI Commands

```bash
# Fetch all PRs and comments
cit fetch --user {username} --since 2025-06-09

# Analyze and filter comments (creates analyzed_comments.json)
cit analyze --user {username}

# Generate PR quality breakdown (uses analyzed valid)
cit pr-breakdown --user {username}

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

**Cleaned**: Remove empty + duplicate comments
- Used for learning: Your self-reflection + AI + humans = comprehensive learning

**Analyzed Valid (5)**: Additional filters:
- Remove self-comment (1)
- Remove outdated AI (1 Graphite on deleted commit)
- Keep 1 Graphite + 1 Copilot (valuable AI) + 4 humans = 6 external feedback

**Result**:
- PR Quality: 6 valid comments (measures external feedback quality)
- Coding Guide: 8 cleaned comments (learns from all insights)

## File Locations

```
contributions-insights-toolkit/
├── data/
│   └── {username}/
│       ├── raw_comments.json        # All comments
│       ├── cleaned_comments.json    # Valid comments
│       └── analyzed_comments.json   # Categorized
├── output/
│   ├── dashboards/
│   │   └── pr_breakdown_{username}.html
│   └── guides/
│       └── {username}_coding_standards_index.html
```

## Key Principles

1. **Decoupled Features**: PR quality and coding standards are independent
2. **Purpose-Driven Filtering**: Each dataset has a specific use case
3. **No Data Loss**: Raw data preserved for future analysis
4. **Transparent Processing**: Clear documentation of what's filtered at each stage

