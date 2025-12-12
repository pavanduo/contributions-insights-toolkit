"""
Filter Chain implementation.

Implements Chain of Responsibility pattern for comment filtering.
"""

from typing import List
from src.domain.models.comment import Comment
from src.interfaces.analyzer import IFilter


class FilterChain:
    """
    Orchestrates multiple filters in a chain.
    
    Implements Chain of Responsibility pattern.
    Follows Single Responsibility Principle - only chains filters.
    """
    
    def __init__(self):
        """Initialize empty filter chain."""
        self._filters: List[IFilter] = []
    
    def add_filter(self, filter_instance: IFilter) -> 'FilterChain':
        """
        Add a filter to the chain.
        
        Args:
            filter_instance: Filter to add
            
        Returns:
            Self for method chaining (Fluent Interface pattern)
        """
        self._filters.append(filter_instance)
        return self
    
    def apply(self, comments: List[Comment]) -> List[Comment]:
        """
        Apply all filters in sequence.
        
        Args:
            comments: Initial list of comments
            
        Returns:
            Filtered list after all filters applied
        """
        result = comments
        for filter_instance in self._filters:
            result = filter_instance.filter(result)
        return result
    
    def get_filter_names(self) -> List[str]:
        """
        Get names of all filters in chain.
        
        Returns:
            List of filter names
        """
        return [f.get_filter_name() for f in self._filters]
    
    def clear(self) -> None:
        """Remove all filters from chain."""
        self._filters.clear()

