"""Jira Credentials - Value Object for Jira authentication."""
from dataclasses import dataclass

@dataclass(frozen=True)
class JiraCredentials:
    """Immutable credentials for Jira API. Uncle Bob: group traveling data."""
    
    username: str
    email: str
    api_token: str
    base_url: str
    
    def __post_init__(self) -> None:
        """Validate credentials. SLAP: validate each field."""
        self._validate_username()
        self._validate_email()
        self._validate_token_and_url()
    
    def _validate_username(self) -> None:
        """Validate username."""
        if not self.username:
            raise ValueError("Username cannot be empty")
    
    def _validate_email(self) -> None:
        """Validate email."""
        if not self.email or '@' not in self.email:
            raise ValueError("Invalid email format")
    
    def _validate_token_and_url(self) -> None:
        """Validate token and URL."""
        if not self.api_token:
            raise ValueError("API token cannot be empty")
        if not self.base_url or not self.base_url.startswith('http'):
            raise ValueError("Invalid base URL")
