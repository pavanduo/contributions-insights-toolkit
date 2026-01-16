"""Filter Factory - OCP Compliant."""
from typing import Callable, Dict, List
from src.domain.models.comment import Comment
from src.infrastructure.interfaces.analyzer import IFilter
from src.features.code_review.filters.comment_filter import CommentFilter
from src.infrastructure.config.filter_config import BOT_AUTHORS, IGNORED_PATTERNS, AI_AUTHORS

# Extractors: Pure functions
def extract_author(comment: Comment) -> str:
    """Extract author for filtering."""
    return comment.author

def extract_body(comment: Comment) -> str:
    """Extract body for filtering."""
    return comment.body

# Filter registry: Data-driven configuration
FILTER_CONFIGS: Dict[str, Dict] = {
    'bot': {'name': 'BotFilter', 'patterns': BOT_AUTHORS, 'extractor': extract_author},
    'pattern': {'name': 'PatternFilter', 'patterns': IGNORED_PATTERNS, 'extractor': extract_body},
    'ai': {'name': 'AIFilter', 'patterns': AI_AUTHORS, 'extractor': extract_author},
}

class FilterFactory:
    """Creates filters from configuration. OCP: Add filters to FILTER_CONFIGS."""
    
    @staticmethod
    def create(filter_type: str) -> IFilter:
        """Create filter from config. SLAP: validate, get config, create."""
        FilterFactory._validate_filter_type(filter_type)
        config = FILTER_CONFIGS[filter_type]
        return FilterFactory._create_comment_filter(config)
    
    @staticmethod
    def _validate_filter_type(filter_type: str) -> None:
        """Validate filter type exists."""
        if filter_type not in FILTER_CONFIGS:
            raise ValueError(f"Unknown filter: {filter_type}")
    
    @staticmethod
    def _create_comment_filter(config: Dict) -> IFilter:
        """Create CommentFilter from config."""
        return CommentFilter(
            name=config['name'],
            patterns=config['patterns'],
            extractor=config['extractor'],
        )
    
    @staticmethod
    def create_standard_chain() -> List[IFilter]:
        """Create standard filter chain. SLAP: create list."""
        return [FilterFactory.create('bot'), FilterFactory.create('pattern')]
