# Uncle Bob Refactoring Guide - Path to 100%

## Current Status
- **76.3% compliance** (187/245 methods)  
- **58 methods remaining** to reach 100%
- **All tests passing** (141/141)
- **100% code quality** maintained

## Systematic SLAP-Based Refactoring Approach

### Phase 1: +1 Violations (10 remaining) - EASIEST
**Target: 6→5 lines for public methods**

Files to refactor:
1. `src/analyzers/comment_filter.py`
   - `__init__`: 6→5 (extract component init)
   - `filter_comments`: 6→5 (extract impl call)

2. `src/analyzers/comment_analyzer.py`
   - `__init__`: 6→5 (extract _init_components)

3. `src/analyzers/metrics_calculator.py`
   - `calculate`: 6→5 (extract one metric calc)
   
4. `src/generators/html_generator.py`
   - `generate_comment_browser`: 6→5 (extract save logic)

5. `src/generators/pr_breakdown/tier_config.py`
   - `get_tier`: 6→5 (extract tier lookup)

6. `src/generators/pr_breakdown/stats_calculator.py`
   - `group_by_pr`: 6→5 (use dict comprehension)

7. `src/domain/models/analysis_request.py`
   - `validate_date_range`: 6→5 (extract format check)

**SLAP Pattern for +1 Violations:**
```python
# BEFORE (6 lines)
def method(self, arg):
    """Do something."""
    step1 = initialize()
    step2 = process(step1)
    step3 = finalize(step2)
    return step3

# AFTER (5 lines) - Extract lower-level detail
def method(self, arg):
    """Do something. SLAP: init, process, finalize."""
    step1 = initialize()
    result = _process_and_finalize(step1)
    return result

def _process_and_finalize(step1):
    """Process and finalize."""
    step2 = process(step1)
    return finalize(step2)
```

### Phase 2: +2 Violations (20 methods) - MODERATE
**Target: 7→5 lines for public methods**

Key files:
- `src/analyzers/comment_categorizer.py` - categorize
- `src/fetchers/github_fetcher.py` - fetch_user_prs
- `src/generators/pr_breakdown/stats_calculator.py` - calculate_tier_distribution
- `src/generators/code_review/confidence_scorer.py` - calculate_score
- And 16 more...

**SLAP Pattern for +2 Violations:**
```python
# BEFORE (7 lines)
def method(self, arg):
    """Do something."""
    prep = prepare(arg)
    if condition:
        result = process_a(prep)
    else:
        result = process_b(prep)
    return finalize(result)

# AFTER (5 lines) - Extract conditional logic
def method(self, arg):
    """Do something. SLAP: prepare, branch, finalize."""
    prep = prepare(arg)
    result = _select_processor(prep, condition)
    return finalize(result)

def _select_processor(prep, condition):
    """Select and run appropriate processor."""
    return process_a(prep) if condition else process_b(prep)
```

### Phase 3: Private Methods (10 methods) - MODERATE  
**Target: 11-15→10 lines for private methods**

Files:
- `src/analyzers/metrics_calculator.py` - _pr_metrics (11→10)
- `src/cli/init_command.py` - _build_config (11→10)
- `src/generators/multi_engineer_comparison_generator.py` - _calculate_totals (11→10)
- `src/generators/code_review/generator.py` - _categorize_all (11→10)
- `src/services/tier_calculator.py` - _create_tier (12→10)
- And 5 more...

**SLAP Pattern for Private Methods:**
Same approach, but higher line limit (≤10 instead of ≤5)

### Phase 4: Larger Violations (18 methods) - COMPLEX
**Target: 8-14→5 lines for public methods**

These require more significant SLAP application:
- Extract multiple levels of helpers
- May need 2-3 helper functions per method
- Careful to maintain logic correctness

**Example - 10 line method:**
```python
# BEFORE (10 lines)
def complex_method(self, data):
    """Complex processing."""
    validated = validate(data)
    step1 = process_step1(validated)
    step2 = process_step2(step1)
    if needs_special:
        step3 = special_process(step2)
    else:
        step3 = normal_process(step2)
    final = finalize(step3)
    return final

# AFTER (5 lines) - Multiple extractions
def complex_method(self, data):
    """Complex processing. SLAP: validate, process, finalize."""
    validated = validate(data)
    processed = _process_steps(validated)
    return finalize(processed)

def _process_steps(validated):
    """Process through all steps."""
    step1 = process_step1(validated)
    step2 = process_step2(step1)
    return _apply_special_logic(step2)

def _apply_special_logic(step2):
    """Apply special or normal processing."""
    return special_process(step2) if needs_special else normal_process(step2)
```

## Testing Strategy

**After EVERY file:**
```bash
python3 -m pytest tests/ -q --tb=no
```

**If tests fail:**
1. Read error message carefully
2. Check if interface changed (function→class or vice versa)
3. Check if method signature changed
4. Check if imports broke
5. Revert and try different extraction

## Commit Strategy

**After every 2-3 successful file refactorings:**
```bash
git add <files>
git commit -m "SLAP: <files> - methods to Uncle Bob ideal

<file>: method 6→5 lines
- Extracted <helper>
- SLAP: <high level description>

All tests passing ✅  
Uncle Bob: X% → Y%"
git push origin main
```

## Key Success Factors

✅ **Read original implementation first** - Understand before changing
✅ **Maintain exact interfaces** - Function stays function, class stays class  
✅ **SLAP throughout** - Each method at single abstraction level
✅ **Test immediately** - Catch breaks early
✅ **Commit frequently** - Preserve progress
✅ **One file at a time** - Don't batch too much

## Estimated Timeline

- Phase 1 (+1 violations, 10 methods): 1-2 hours
- Phase 2 (+2 violations, 20 methods): 2-3 hours
- Phase 3 (Private methods, 10 methods): 1 hour  
- Phase 4 (Larger violations, 18 methods): 2-3 hours

**Total: 6-9 hours of systematic refactoring**

## Progress Tracking

Update after each phase:
```bash
python3 /tmp/uncle_bob_analysis.py
```

Target: 245/245 methods (100%) 🎯

