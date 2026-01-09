# Template Restoration Plan

## Issue
Generated HTML has deeply deviated look and feel from the reference commits.

## Root Cause
My Jinja2 templates have simplified/different styling compared to the programmatic HTML from monolithic commits.

## Reference Commits
- PR Breakdown: `2c1015d` - 1111 lines of HTML with gradient purple styling
- Code Review Analysis: `67a5155` - 733 lines of HTML with dark theme + master-detail layout

## Key Differences Found

### PR Breakdown (`test_pr_breakdown.html`)
**Current Template Issues:**
- Simplified styling
- Missing some gradient effects
- Possible structural differences

### Code Review Analysis (`test_user_code_review_analysis.html`)
**Current Template Issues:**
- Using light background (`#f5f7fa`) instead of DARK (`#0a0e27`)
- Using `sidebar/content` class names instead of `master-panel/detail-panel`
- Missing the full-height app structure
- Strong gradient colors on active items vs. soft highlight (`#e8f4f8`)
- Missing detailed confidence badge styles
- Different panel widths and styling

## Solution
Extract the EXACT HTML/CSS from reference commits and convert to Jinja2 templates with variable substitution, preserving ALL styling.

## Next Steps
1. Extract complete HTML from `2c1015d:src/generators/pr_breakdown_generator.py` (lines 150-1260)
2. Extract complete HTML from `67a5155:src/generators/code_review_analysis_generator.py` (lines 334-1067)
3. Convert f-string interpolations to Jinja2 syntax
4. Preserve ALL CSS exactly as-is
5. Test and validate HTML output matches reference
