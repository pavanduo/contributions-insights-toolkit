"""Validation check functions (Part 1: Username, Date, Repo)."""

import re
from datetime import datetime
from src.exceptions import ValidationError


# Username validators

def check_username_not_empty(username: str) -> None:
    """Check username not empty."""
    if not username:
        raise ValidationError("Username cannot be empty")

def check_username_length(username: str) -> None:
    """Check username length."""
    if len(username) > 39:
        raise ValidationError("Username too long (max 39 characters)")

def check_username_format(username: str) -> None:
    """Check username format."""
    if not re.match(r'^[a-zA-Z0-9-]+$', username):
        raise ValidationError("Username can only contain alphanumeric characters and hyphens")

def check_username_edges(username: str) -> None:
    """Check username edges."""
    if username.startswith('-') or username.endswith('-'):
        raise ValidationError("Username cannot start or end with a hyphen")


# Date validators

def check_date_not_empty(date_string: str) -> None:
    """Check date not empty."""
    if not date_string:
        raise ValidationError("Date cannot be empty")

def check_date_format(date_string: str) -> None:
    """Check date format. SLAP: delegate parsing."""
    try:
        _parse_date_strict(date_string)
    except ValueError:
        raise ValidationError(f"Invalid date format: {date_string}. Expected YYYY-MM-DD")


# Repository validators

def check_repo_not_empty(repo: str) -> None:
    """Check repo not empty."""
    if not repo:
        raise ValidationError("Repository cannot be empty")

def check_repo_format(repo: str) -> None:
    """Check repo format."""
    if '/' not in repo or repo.count('/') != 1:
        raise ValidationError("Repository must be in format 'owner/repo'")

def check_repo_parts(repo: str) -> None:
    """Check repo parts."""
    owner, name = repo.split('/')
    if not owner or not name:
        raise ValidationError("Both owner and repository name must be provided")


# Private helper

def _parse_date_strict(date_string: str) -> datetime:
    """Parse date with strict format."""
    return datetime.strptime(date_string, '%Y-%m-%d')
