"""Quality Thresholds - Thresholds for comment quality assessment."""
from dataclasses import dataclass


@dataclass(frozen=True)
class QualityThresholds:
    """Thresholds for comment quality assessment."""
    very_short: int = 20      # Comments shorter than this are very low quality
    short: int = 40           # Comments shorter than this are low quality
    substantive: int = 80     # Comments longer than this are substantive
    ack_max_length: int = 100 # Max length for acknowledgment-only detection
    min_score: int = 65       # Minimum score to be considered valid


DEFAULT_THRESHOLDS = QualityThresholds()
