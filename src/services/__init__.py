"""Services module for the contributions insights toolkit."""

# Core services (shared infrastructure)
from src.services.core import (
    Orchestrator,
    DependencyFactory,
    TemplateRenderer,
    ComparisonService,
    ValidationService,
)

# Feature-specific services
from src.services.pr_listing import TierCalculator
from src.services.code_review import DashboardGenerator
from src.services.pre_checks import (
    AnalysisRunner,
    show_code_review_workflow,
    AutomatedChecklistGenerator,
    ClaudeAnalyzer,
    AnalyzedAdvice,
    deduplicate_advice,
)

__all__ = [
    # Core
    'Orchestrator',
    'DependencyFactory',
    'TemplateRenderer',
    'ComparisonService',
    'ValidationService',
    # Features
    'TierCalculator',
    'DashboardGenerator',
    'AnalysisRunner',
    'show_code_review_workflow',
    # API-based workflow
    'AutomatedChecklistGenerator',
    'ClaudeAnalyzer',
    'AnalyzedAdvice',
    'deduplicate_advice',
]
