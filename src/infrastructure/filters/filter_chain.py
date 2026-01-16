"""Chain of Responsibility pattern for comment filters."""
from typing import List
from src.domain.models.comment import Comment
from src.infrastructure.interfaces.analyzer import IFilter


class FilterChain:
    """Applies filters sequentially. All methods ≤5 lines (SLAP)."""
    
    def __init__(self) -> None:
        """Initialize empty filter chain."""
        self.filters: List[IFilter] = []
    
    def add_filter(self, filter_obj: IFilter) -> "FilterChain":
        """Add filter to chain."""
        self._validate_filter(filter_obj)
        self.filters.append(filter_obj)
        return self
    
    def apply(self, comments: List[Comment]) -> List[Comment]:
        """Apply all filters sequentially."""
        result = comments
        result = self._apply_all_filters(result)
        return result
    
    def clear(self) -> None:
        """Remove all filters."""
        self.filters.clear()
    
    def get_filter_names(self) -> List[str]:
        """Get names of all filters."""
        return [f.get_filter_name() for f in self.filters]
    
    # Private helpers
    
    def _apply_all_filters(self, comments: List[Comment]) -> List[Comment]:
        """Apply each filter in sequence."""
        result = comments
        for filter_obj in self.filters:
            result = filter_obj.filter(result)
        return result
    
    def _validate_filter(self, filter_obj) -> None:
        """Validate filter has required interface."""
        if not hasattr(filter_obj, 'filter'):
            raise TypeError(f"{filter_obj.__class__.__name__} missing filter() method")
        if not hasattr(filter_obj, 'get_filter_name'):
            raise TypeError(f"{filter_obj.__class__.__name__} missing get_filter_name() method")
