#!/usr/bin/env python3
"""
Additional patterns extracted from forests 65-84 and single paths.
These are the 13+ missing items to reach 138.
"""

ADDITIONAL_ADVICE_ITEMS = [
    # From remaining forests (65-84)
    {"category": "Kotlin Idioms", "title": "Use copy() method parameter syntax, not manual reconstruction", "confidence": "MEDIUM"},
    {"category": "Kotlin Idioms", "title": "Use .orEmpty() instead of explicit null checks with ?: \"\"", "confidence": "LOW"},
    {"category": "Code Quality & Maintainability", "title": "Avoid misleading variable names (e.g., inExperiment when used for both)", "confidence": "MEDIUM"},
    {"category": "Code Quality & Maintainability", "title": "Avoid @JvmOverloads annotation as it's forbidden in codebase", "confidence": "HIGH"},
    {"category": "Android UI", "title": "Use standard isEnabled instead of manual alpha for disabled state", "confidence": "MEDIUM"},
    {"category": "Android UI", "title": "Consider implementing new screens in Compose instead of XML", "confidence": "LOW"},
    {"category": "Code Quality & Maintainability", "title": "Avoid using deprecated UiModel - use alternatives", "confidence": "MEDIUM"},
    {"category": "RxJava & Reactive Patterns", "title": "Put tracking calls inside subscribe block, not before", "confidence": "MEDIUM"},
    {"category": "Testing", "title": "Complete assertion chains with .isTrue(), not just assertThat(bool)", "confidence": "MEDIUM"},
    {"category": "Testing", "title": "Unit tests for Module/DI files may not be necessary", "confidence": "LOW"},
    {"category": "Android UI", "title": "Name dimension resources correctly (Distance vs Duration)", "confidence": "MEDIUM"},
    {"category": "Code Quality & Maintainability", "title": "Group related dimension resources together", "confidence": "LOW"},
    {"category": "Android UI", "title": "Move related views into same layout hierarchy for clarity", "confidence": "MEDIUM"},
    {"category": "Android UI", "title": "Use color variables instead of duplicate drawables for dark mode", "confidence": "MEDIUM"},
    {"category": "Android UI", "title": "Remove unused drawable resources to pass lint", "confidence": "MEDIUM"},
    {"category": "Android UI", "title": "Use proper spacing constants (duoSpacing40 not hardcoded)", "confidence": "LOW"},
    {"category": "Code Quality & Maintainability", "title": "Avoid documenting experiment names that become stale after launch", "confidence": "LOW"},
    {"category": "Kotlin Idioms", "title": "Simplify boolean expressions (direct .isInExperiment instead of when)", "confidence": "LOW"},
    {"category": "Architecture & Separation of Concerns", "title": "Use injectable @Singleton class instead of object for mockability", "confidence": "MEDIUM"},
    {"category": "Code Quality & Maintainability", "title": "Avoid referencing CSV files not in codebase in comments", "confidence": "LOW"},
    {"category": "Code Quality & Maintainability", "title": "Make comment descriptions clearer (e.g., 'users learning from X')", "confidence": "LOW"},
    {"category": "Testing", "title": "Fix object vs class instantiation in tests (remove () for objects)", "confidence": "HIGH"},
    {"category": "Testing", "title": "Use assertThat for all tests, not assertEquals, for better errors", "confidence": "MEDIUM"},
    
    # From single paths analysis
    {"category": "Code Quality & Maintainability", "title": "Convert classes that should be data classes to data classes", "confidence": "MEDIUM"},
    {"category": "Kotlin Idioms", "title": "Check shouldShow flag before nullability when both apply", "confidence": "LOW"},
    {"category": "Code Quality & Maintainability", "title": "Upload reference data to Google Sheets, not local folders", "confidence": "LOW"},
    {"category": "Code Quality & Maintainability", "title": "Update tracking for new user flows", "confidence": "MEDIUM"},
    {"category": "Android UI", "title": "Ensure ViewStub visibility is properly handled", "confidence": "MEDIUM"},
    {"category": "Code Quality & Maintainability", "title": "Export correct drawable sizes (check light/dark match)", "confidence": "MEDIUM"},
]

print(f"\n{'='*100}")
print(f"ADDITIONAL PATTERNS EXTRACTED (To reach 138 total)")
print(f"{'='*100}\n")
print(f"Additional items: {len(ADDITIONAL_ADVICE_ITEMS)}")
print(f"Previous count: 125")
print(f"New total: {125 + len(ADDITIONAL_ADVICE_ITEMS)}")
print(f"Target: 138")
print(f"\n{'='*100}\n")
