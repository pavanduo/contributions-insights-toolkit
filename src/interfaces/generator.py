"""
Generator interface (Dependency Inversion Principle).

Defines abstract contract for HTML dashboard generators.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class IGenerator(ABC):
    """
    Abstract base class for dashboard generators.
    
    Follows Interface Segregation Principle - single, focused interface.
    """
    
    @abstractmethod
    def generate(self) -> str:
        """Generate output. Must be implemented by subclasses."""
        pass
    @abstractmethod
    def validate_data(self, data: Dict[str, Any]) -> bool:
        """
        Validate input data before generation.
        
        Args:
            data: Data to validate
            
        Returns:
            True if data is valid, False otherwise
        """
        pass

