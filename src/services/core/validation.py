"""Validation service for input validation."""
import re
from typing import Optional
from src.infrastructure.exceptions import ValidationError


class ValidationService:
    """Service for validating user inputs."""

    @classmethod
    def validate_username(cls, username: str) -> None:
        """Validate GitHub username format."""
        if not username or not isinstance(username, str):
            raise ValidationError("Username is required")
        if not re.match(r'^[a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?$', username):
            raise ValidationError(f"Invalid username format: {username}")

    @classmethod
    def validate_repo(cls, repo: str) -> None:
        """Validate repository format (owner/repo)."""
        cls._validate_repo_exists(repo)
        cls._validate_repo_format(repo)

    @classmethod
    def _validate_repo_exists(cls, repo: str) -> None:
        """Validate repo is provided."""
        if not repo or not isinstance(repo, str):
            raise ValidationError("Repository is required")

    @classmethod
    def _validate_repo_format(cls, repo: str) -> None:
        """Validate repo format is owner/repo."""
        if '/' not in repo or len(repo.split('/')) != 2:
            raise ValidationError(f"Invalid repo format: {repo}")

    @classmethod
    def validate_date(cls, date_str: str) -> None:
        """Validate date string format (YYYY-MM-DD)."""
        if not date_str:
            return
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', date_str):
            raise ValidationError(f"Invalid date format: {date_str}")

    @classmethod
    def validate_period(cls, period: str) -> None:
        """Validate period string format (e.g., 26W, 6M)."""
        if not period:
            return
        if not re.match(r'^\d+[WMD]$', period.upper()):
            raise ValidationError(f"Invalid period format: {period}")
