# Code Quality Metrics

## Overview

Beyond SOLID and Design Patterns, this codebase enforces **5 critical quality metrics** automatically verified in every commit.

> **Architecture Reference:** For current project structure, see [Architecture Guide](../design/architecture.md). This document uses codebase examples to illustrate quality metrics.

---

## 1. DRY (Don't Repeat Yourself) ✅

### Definition
**Every piece of knowledge must have a single, unambiguous representation.**

### Implementation
- Extract common logic into helper functions
- Use configuration over duplication
- Shared utilities in dedicated modules

### Examples

**✅ Good:**
```python
# src/config/tier_config.py - Single source of truth
QUALITY_TIERS = [
    {'tier': 'Diamond', 'min': 0, 'max': 0},
    {'tier': 'Gold', 'min': 1, 'max': 2},
]

# Used everywhere, defined once
def get_tier(comment_count):
    for tier in QUALITY_TIERS:
        if tier['min'] <= comment_count <= tier['max']:
            return tier
```

**❌ Bad (Duplication):**
```python
# file1.py
def get_tier(count):
    if count == 0: return 'Diamond'
    if 1 <= count <= 2: return 'Gold'

# file2.py - DUPLICATE!
def get_tier(count):
    if count == 0: return 'Diamond'
    if 1 <= count <= 2: return 'Gold'
```

### Automated Verification
```python
def check_dry(self) -> Tuple[bool, float]:
    """DRY - Check for code duplication."""
    duplicates = self._find_duplicates(py_files)
    # Compares methods across files
    # Flags >30% similarity
    score = 100.0 if len(duplicates) == 0 else max(0, 100 - len(duplicates) * 5)
```

**Threshold:** 0 duplicates (>30% similarity)  
**Current Status:** ✅ 0 duplicates

---

## 2. High Cohesion ✅

### Definition
**Elements within a module should be strongly related and focused on a single purpose.**

### Implementation
- Each file has a clear, single purpose
- Related functions grouped together
- No mixing of unrelated concerns

### Examples

**✅ Good (High Cohesion):**
```python
# src/features/code_review/analyzers/comment_filter.py
# ALL methods related to filtering
class CommentFilter:
    def filter_comments(self, comments): ...
    def is_ignored_author(self, author): ...
    def is_ignored_pattern(self, body): ...
    def is_empty(self, comment): ...
```

**❌ Bad (Low Cohesion):**
```python
# utils.py - Mixed concerns!
def filter_comments(comments): ...
def generate_html(data): ...
def fetch_from_api(url): ...
def calculate_statistics(numbers): ...
```

### Automated Verification
```python
def check_cohesion(self) -> Tuple[bool, float]:
    """High Cohesion - Check module cohesion."""
    for f in py_files:
        if self._has_low_cohesion(f):
            # Detects: Many top-level functions + classes
            violations.append(f)
```

**Threshold:** No mixed concerns (classes + many functions)  
**Current Status:** ✅ 100% cohesive

---

## 3. Low Coupling ✅

### Definition
**Minimize dependencies between modules.**

### Implementation
- Max 10 imports per file
- Dependency injection over direct instantiation
- Interfaces over concrete classes

### Examples

**✅ Good (Low Coupling):**
```python
# src/features/ or src/infrastructure/orchestrator.py - 8 imports
from pathlib import Path
from typing import Optional
from src.services.dependency_factory import DependencyFactory
# ... 5 more focused imports
```

**❌ Bad (High Coupling):**
```python
# bad_orchestrator.py - 25 imports!
from src.fetchers.github_fetcher import GitHubFetcher
from src.fetchers.jira_fetcher import JiraFetcher
from src.analyzers.comment_analyzer import CommentAnalyzer
from src.analyzers.comment_filter import CommentFilter
from src.analyzers.comment_categorizer import CommentCategorizer
# ... 20 more imports
```

### Automated Verification
```python
def check_coupling(self) -> Tuple[bool, float]:
    """Low Coupling - Check dependencies."""
    for f in py_files:
        imports = self._count_imports(f)
        if imports > 10:  # Max 10 imports
            violations.append(f)
```

**Threshold:** ≤ 10 imports per file  
**Current Status:** ✅ All files ≤ 10 imports

---

## 4. SLAP (Single Level of Abstraction Principle) ✅

### Definition
**All statements in a function should be at the same level of abstraction.**

### Implementation
- High-level methods call other methods
- Low-level operations extracted to helpers
- No mixing loops + business logic + I/O

### Examples

**✅ Good (Single Level):**
```python
def calculate_week_data(comments, start_date_str):
    """High-level orchestration."""
    start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
    weekly_data = defaultdict(lambda: {'prs': set(), 'comments': 0})
    
    for comment in comments:
        week_num = _get_week_number(comment, start_date)  # Delegate
        if week_num > 0:
            _add_to_week(weekly_data, week_num, comment)  # Delegate
    
    return weekly_data

def _get_week_number(comment, start_date):
    """Low-level calculation - extracted."""
    comment_date = datetime.strptime(comment['created_at'][:10], '%Y-%m-%d')
    weeks_diff = (comment_date - start_date).days // 7
    return weeks_diff + 1
```

**❌ Bad (Mixed Levels):**
```python
def calculate_week_data(comments, start_date_str):
    # HIGH LEVEL: Parsing
    start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
    
    # LOW LEVEL: Date arithmetic
    for comment in comments:
        comment_date = datetime.strptime(comment['created_at'][:10], '%Y-%m-%d')
        weeks_diff = (comment_date - start_date).days // 7
        week_num = weeks_diff + 1
        
        # MEDIUM LEVEL: Data structure manipulation
        if week_num not in weekly_data:
            weekly_data[week_num] = {'prs': set(), 'comments': 0}
        weekly_data[week_num]['prs'].add(comment['pr_number'])
        weekly_data[week_num]['comments'] += 1
```

### Automated Verification
```python
def check_slap(self) -> Tuple[bool, float]:
    """SLAP - Single Level of Abstraction."""
    for f in py_files:
        for method in ast.walk(ast.parse(open(f).read())):
            if self._violates_slap(method):
                # Detects: Loops + conditionals + low-level ops
                violations.append((f, method.name))
```

**Detection Logic:**
- Has loops AND conditionals AND >3 low-level operations
- 15-line limit naturally enforces SLAP

**Current Status:** ✅ 100% SLAP compliant

---

## 5. Meaningful Names ✅

### Definition
**Names should reveal intent, be pronounceable, and searchable.**

### Implementation
- Descriptive variable names
- No single-letter variables (except loops)
- No abbreviations unless standard

### Examples

**✅ Good:**
```python
def calculate_cumulative_avg(weekly_data, week):
    """Clear, descriptive names."""
    cumulative_prs = _count_cumulative_prs(weekly_data, week)
    cumulative_comments = _count_cumulative_comments(weekly_data, week)
    return round(cumulative_comments / cumulative_prs, 2)
```

**❌ Bad:**
```python
def calc(d, w):
    """Cryptic names."""
    x = _cnt_p(d, w)
    y = _cnt_c(d, w)
    return round(y / x, 2)
```

**❌ Bad (Poor names):**
```python
tmp = data.split(',')
temp = [x for x in tmp if is_valid(x)]
a = process(temp)
b = transform(a)
```

### Automated Verification
```python
def check_names(self) -> Tuple[bool, float]:
    """Meaningful names - Check variable quality."""
    poor_names = ['a', 'b', 'c', 'x', 'y', 'z', 'tmp', 'temp']
    
    for f in py_files:
        content = open(f).read()
        for name in poor_names:
            if f' {name} =' in content or f' {name}:' in content:
                violations.append(f)
```

**Blacklist:** `a`, `b`, `c`, `x`, `y`, `z`, `tmp`, `temp`  
**Exception:** Loop variables (`for i in range()`)  
**Current Status:** ✅ No poor names

---

## Summary: Quality Metrics in Pre-Commit

| Metric | Threshold | Detection Method | Automated |
|--------|-----------|------------------|-----------|
| **DRY** | 0 duplicates (>30%) | AST method comparison | ✅ Yes |
| **Cohesion** | Single purpose | Classes + functions count | ✅ Yes |
| **Coupling** | ≤ 10 imports | Import statement count | ✅ Yes |
| **SLAP** | Single level | AST abstraction analysis | ✅ Yes |
| **Names** | No poor names | Blacklist pattern match | ✅ Yes |

---

## Benefits

1. **Readability** - Code is self-documenting
2. **Maintainability** - Easy to understand and modify
3. **Testability** - Focused, cohesive units
4. **Performance** - No duplicate work
5. **Scalability** - Low coupling enables growth

---

## References

- Robert C. Martin, "Clean Code"
- Martin Fowler, "Refactoring"
- Steve McConnell, "Code Complete"
