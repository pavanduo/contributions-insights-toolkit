"""Validation helper functions (Part 2: Email, Path, Data, Port)."""
from pathlib import Path
import re
from src.exceptions import ValidationError

# Email validators
def check_email_not_empty(email: str) -> None:
    """Check email not empty."""
    if not email:
        raise ValidationError("Email cannot be empty")

def check_email_format(email: str) -> None:
    """Check email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        raise ValidationError(f"Invalid email format: {email}")

# Path validators
def check_path_not_empty(path: str, path_type: str) -> None:
    """Check path not empty."""
    if not path:
        raise ValidationError(f"{path_type.capitalize()} path cannot be empty")

def check_path_exists(path: str, path_type: str) -> None:
    """Check path exists. SLAP: check exists, check type."""
    _verify_path_exists(path, path_type)
    _verify_path_type(path, path_type)

def _verify_path_exists(path: str, path_type: str) -> None:
    """Verify path exists."""
    if not Path(path).exists():
        raise ValidationError(f"{path_type.capitalize()} not found: {path}")

def _verify_path_type(path: str, path_type: str) -> None:
    """Verify path type matches."""
    path_obj = Path(path)
    if path_type == "file" and not path_obj.is_file():
        raise ValidationError(f"Path is not a file: {path}")
    if path_type == "directory" and not path_obj.is_dir():
        raise ValidationError(f"Path is not a directory: {path}")

# Data validators
def check_data_not_empty(data: list, data_type: str) -> None:
    """Check data list not empty."""
    if not data:
        raise ValidationError(f"No {data_type} found")

def check_data_file_exists(data_path: Path, data_type: str) -> None:
    """Check data file exists."""
    if not data_path.exists():
        raise ValidationError(f"No {data_type} found. Run analysis first with: toolkit run <username>")

# Port validators
def check_port_min(port: int) -> None:
    """Check port is not privileged."""
    if port < 1024:
        raise ValidationError(f"Port {port} is privileged (use >= 1024)")

def check_port_max(port: int) -> None:
    """Check port not too high."""
    if port > 65535:
        raise ValidationError(f"Port {port} exceeds max (65535)")
