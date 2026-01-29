"""Filter thresholds for comment quality scoring."""

# Length thresholds
VERY_SHORT_THRESHOLD = 20  # Comments below this are likely noise
SHORT_THRESHOLD = 40       # Comments below this need extra value

# Acknowledgment filter
ACKNOWLEDGMENT_MAX_LENGTH = 100  # Max length for ack-only filter

# Quality threshold (minimum score to be valid)
QUALITY_THRESHOLD = 65
