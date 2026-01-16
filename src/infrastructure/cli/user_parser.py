"""User configuration parsing - All methods ≤ 15 lines."""

from typing import List, Dict, Tuple, Optional, Any
from src.infrastructure.exceptions import ValidationError

def parse_users(user_strings, default_period) -> list:
    """Parse multiple user configuration strings."""
    return [parse_user_config(u, default_period) for u in user_strings]

def parse_user_config(user_str, default_period) -> dict:
    """Parse single user. SLAP: split, validate, route."""
    parts = user_str.split(':')
    _validate_parts(parts, user_str)
    return _route_to_parser(parts, default_period)

def _validate_parts(parts: List[str], user_str: str) -> None:
    """Validate parts count."""
    if len(parts) < 2:
        raise ValidationError(f"Invalid format: {user_str}")

def _route_to_parser(parts: List[str], default_period: str) -> Dict:
    """Route to appropriate parser."""
    username = parts[0]
    if parts[1].startswith('pr='):
        return _parse_pr_config(username, parts, default_period)
    return _parse_date_config(username, parts, default_period)

def _parse_pr_config(username: str, parts: List[str], default_period: str) -> Dict[str, Any]:
    """Parse PR-based configuration."""
    pr_num = parts[1].replace('pr=', '')
    period = parts[2] if len(parts) > 2 else default_period
    
    return {
        'username': username,
        'start_pr': int(pr_num),
        'period': period
    }

def _parse_date_config(username: str, parts: List[str], default_period: str) -> Dict[str, Any]:
    """Parse date-based configuration."""
    start_date = parts[1]
    period = parts[2] if len(parts) > 2 else default_period
    
    return {
        'username': username,
        'start_date': start_date,
        'period': period
    }

def parse_user_list(user_str) -> list:
    """Parse comma-separated user list."""
    if not user_str:
        return []
    return [u.strip() for u in user_str.split(',') if u.strip()]
