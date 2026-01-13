"""Category Definitions for Code Review Analysis - Semantically Organized"""
from .android_categories import ANDROID_CATEGORIES
from .kotlin_categories import KOTLIN_CATEGORIES
from .reactive_categories import REACTIVE_CATEGORIES
from .code_quality_categories import CODE_QUALITY_CATEGORIES
from .engineering_categories import ENGINEERING_CATEGORIES
from .domain_categories import DOMAIN_CATEGORIES

# Merge all category groups
CATEGORIES = {
    **ANDROID_CATEGORIES,      # Android & Lifecycle, Jetpack Compose, UI/UX, Resources
    **KOTLIN_CATEGORIES,        # Kotlin Idioms, Coroutines & Flow, Null Safety
    **REACTIVE_CATEGORIES,      # RxJava & Reactive Patterns
    **CODE_QUALITY_CATEGORIES,  # Naming, Style, Docs, Performance
    **ENGINEERING_CATEGORIES,   # Architecture, Logic, Testing
    **DOMAIN_CATEGORIES         # Experiments & A/B Testing
}
