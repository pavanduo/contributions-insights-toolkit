"""Custom exception hierarchy for type-safe error handling."""


class ToolkitError(Exception):
    """Base exception for all toolkit errors."""
    
    def __init__(self, message: str, details: dict = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class ValidationError(ToolkitError):
    """Invalid input data."""
    pass


class FetchError(ToolkitError):
    """Failed to fetch data from external source."""
    pass


class AnalysisError(ToolkitError):
    """Failed to analyze data."""
    pass


class GenerationError(ToolkitError):
    """Failed to generate output."""
    pass


class StorageError(ToolkitError):
    """Failed to read/write storage."""
    pass


class ConfigurationError(ToolkitError):
    """Invalid configuration."""
    pass
