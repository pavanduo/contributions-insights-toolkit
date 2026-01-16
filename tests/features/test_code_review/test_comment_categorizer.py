"""Tests for comment categorization."""
import pytest
from src.features.code_review.analyzers.comment_categorizer import (
    categorize_comment,
    get_category_confidence,
    is_valid_category
)


class TestCommentCategorizer:
    """Test comment categorization logic."""
    
    def test_categorize_rxjava_comment(self):
        """Test categorizing RxJava-related comments."""
        comment = "You should use Flowable.defer to avoid side effects"
        category = categorize_comment(comment)
        assert category is not None
        assert 'RxJava' in str(category) or 'Reactive' in str(category)
    
    def test_categorize_architecture_comment(self):
        """Test categorizing architecture comments."""
        comment = "This should be refactored into a separate service"
        category = categorize_comment(comment)
        assert category is not None
    
    def test_categorize_generic_comment(self):
        """Test categorizing generic comments."""
        comment = "LGTM"
        category = categorize_comment(comment)
        assert category is not None
    
    def test_get_category_confidence(self):
        """Test getting confidence for a category."""
        confidence = get_category_confidence("Architecture", strong_matches=2)
        assert confidence > 0
        assert confidence <= 100
    
    def test_is_valid_category(self):
        """Test category validation."""
        assert is_valid_category("Architecture") is True
        assert is_valid_category("InvalidCategory") is False

