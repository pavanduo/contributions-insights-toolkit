"""
Analyzer interface (Dependency Inversion Principle).

Defines abstract contract for comment analyzers.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
from src.domain.models.comment import Comment


class IAnalyzer(ABC):
    """
    Abstract base class for comment analyzers.
    
    Follows Interface Segregation Principle.
    """
    
    @abstractmethod
    def analyze(self, comments: List[Comment]) -> Dict[str, Any]:
        """
        Analyze comments and return structured results.
        
        Args:
            comments: List of Comment objects to analyze
            
        Returns:
            Dictionary with analysis results
        """
        pass


class IFilter(ABC):
    """
    Abstract base class for comment filters.
    
    Part of Chain of Responsibility pattern.
    """
    
    @abstractmethod
    def filter(self, comments: List[Comment]) -> List[Comment]:
        """
        Filter comments based on specific criteria.
        
        Args:
            comments: List of Comment objects
            
        Returns:
            Filtered list of Comment objects
        """
        pass
    
    @abstractmethod
    def get_filter_name(self) -> str:
        """
        Get human-readable name of this filter.
        
        Returns:
            Filter name
        """
        pass

