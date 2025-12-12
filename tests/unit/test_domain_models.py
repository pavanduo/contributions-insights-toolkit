"""
Unit tests for domain models.

Achieves 100% coverage for PR, Comment, and QualityTier models.
"""

import pytest
from src.domain.models.pr import PullRequest
from src.domain.models.comment import Comment, CommentType
from src.domain.models.quality_tier import QualityTier, TierLevel


class TestPullRequest:
    """Test suite for PullRequest model."""
    
    def test_create_valid_pr(self):
        """Test creating a valid PR."""
        pr = PullRequest(
            number=123,
            title="Fix bug",
            author="testuser",
            created_at="2025-01-01",
            url="https://github.com/repo/pull/123"
        )
        assert pr.number == 123
        assert pr.title == "Fix bug"
        assert pr.author == "testuser"
    
    def test_pr_is_merged_when_merged_at_present(self):
        """Test is_merged returns True when merged_at is set."""
        pr = PullRequest(
            number=123,
            title="Fix bug",
            author="testuser",
            created_at="2025-01-01",
            url="https://github.com/repo/pull/123",
            merged_at="2025-01-02"
        )
        assert pr.is_merged() is True
    
    def test_pr_is_not_merged_when_merged_at_absent(self):
        """Test is_merged returns False when merged_at is None."""
        pr = PullRequest(
            number=123,
            title="Fix bug",
            author="testuser",
            created_at="2025-01-01",
            url="https://github.com/repo/pull/123"
        )
        assert pr.is_merged() is False
    
    def test_pr_number_must_be_positive(self):
        """Test validation fails for non-positive PR number."""
        with pytest.raises(ValueError, match="PR number must be positive"):
            PullRequest(
                number=0,
                title="Fix bug",
                author="testuser",
                created_at="2025-01-01",
                url="https://github.com/repo/pull/123"
            )
    
    def test_pr_title_cannot_be_empty(self):
        """Test validation fails for empty title."""
        with pytest.raises(ValueError, match="PR title cannot be empty"):
            PullRequest(
                number=123,
                title="",
                author="testuser",
                created_at="2025-01-01",
                url="https://github.com/repo/pull/123"
            )
    
    def test_pr_author_cannot_be_empty(self):
        """Test validation fails for empty author."""
        with pytest.raises(ValueError, match="PR author cannot be empty"):
            PullRequest(
                number=123,
                title="Fix bug",
                author="",
                created_at="2025-01-01",
                url="https://github.com/repo/pull/123"
            )


class TestComment:
    """Test suite for Comment model."""
    
    def test_create_valid_comment(self):
        """Test creating a valid comment."""
        comment = Comment(
            id="comment123",
            author="reviewer",
            body="Looks good",
            created_at="2025-01-01",
            pr_number=123,
            comment_type=CommentType.REVIEW
        )
        assert comment.id == "comment123"
        assert comment.author == "reviewer"
        assert comment.comment_type == CommentType.REVIEW
    
    def test_is_from_bot_returns_true_for_bot(self):
        """Test is_from_bot detects bot comments."""
        comment = Comment(
            id="comment123",
            author="duolingo-jenkins",
            body="Build passed",
            created_at="2025-01-01",
            pr_number=123,
            comment_type=CommentType.GENERAL
        )
        assert comment.is_from_bot() is True
    
    def test_is_from_bot_returns_false_for_human(self):
        """Test is_from_bot returns False for human."""
        comment = Comment(
            id="comment123",
            author="reviewer",
            body="Looks good",
            created_at="2025-01-01",
            pr_number=123,
            comment_type=CommentType.REVIEW
        )
        assert comment.is_from_bot() is False
    
    def test_is_from_ai_returns_true_for_graphite(self):
        """Test is_from_ai detects Graphite comments."""
        comment = Comment(
            id="comment123",
            author="graphite-app[bot]",
            body="Code review",
            created_at="2025-01-01",
            pr_number=123,
            comment_type=CommentType.INLINE
        )
        assert comment.is_from_ai() is True
    
    def test_is_from_ai_returns_true_for_copilot(self):
        """Test is_from_ai detects Copilot comments."""
        comment = Comment(
            id="comment123",
            author="copilot",
            body="Suggestion",
            created_at="2025-01-01",
            pr_number=123,
            comment_type=CommentType.INLINE
        )
        assert comment.is_from_ai() is True
    
    def test_is_empty_returns_true_for_empty_body(self):
        """Test is_empty detects empty comments."""
        comment = Comment(
            id="comment123",
            author="reviewer",
            body="",
            created_at="2025-01-01",
            pr_number=123,
            comment_type=CommentType.REVIEW
        )
        assert comment.is_empty() is True
    
    def test_is_empty_returns_true_for_whitespace_only(self):
        """Test is_empty detects whitespace-only comments."""
        comment = Comment(
            id="comment123",
            author="reviewer",
            body="   \n\t  ",
            created_at="2025-01-01",
            pr_number=123,
            comment_type=CommentType.REVIEW
        )
        assert comment.is_empty() is True
    
    def test_is_empty_returns_false_for_valid_body(self):
        """Test is_empty returns False for valid content."""
        comment = Comment(
            id="comment123",
            author="reviewer",
            body="Looks good",
            created_at="2025-01-01",
            pr_number=123,
            comment_type=CommentType.REVIEW
        )
        assert comment.is_empty() is False
    
    def test_comment_id_cannot_be_empty(self):
        """Test validation fails for empty ID."""
        with pytest.raises(ValueError, match="Comment ID cannot be empty"):
            Comment(
                id="",
                author="reviewer",
                body="Looks good",
                created_at="2025-01-01",
                pr_number=123,
                comment_type=CommentType.REVIEW
            )
    
    def test_comment_author_cannot_be_empty(self):
        """Test validation fails for empty author."""
        with pytest.raises(ValueError, match="Comment author cannot be empty"):
            Comment(
                id="comment123",
                author="",
                body="Looks good",
                created_at="2025-01-01",
                pr_number=123,
                comment_type=CommentType.REVIEW
            )
    
    def test_comment_pr_number_must_be_positive(self):
        """Test validation fails for non-positive PR number."""
        with pytest.raises(ValueError, match="PR number must be positive"):
            Comment(
                id="comment123",
                author="reviewer",
                body="Looks good",
                created_at="2025-01-01",
                pr_number=0,
                comment_type=CommentType.REVIEW
            )


class TestQualityTier:
    """Test suite for QualityTier model."""
    
    def test_create_valid_tier(self):
        """Test creating a valid tier."""
        tier = QualityTier(
            level=TierLevel.GOLD,
            label="Gold",
            emoji="🥇",
            color="#fff8dc",
            description="Excellent",
            min_comments=1,
            max_comments=2
        )
        assert tier.level == TierLevel.GOLD
        assert tier.label == "Gold"
    
    def test_diamond_tier_is_acceptable(self):
        """Test Diamond tier is acceptable."""
        tier = QualityTier(
            level=TierLevel.DIAMOND,
            label="Diamond",
            emoji="💎",
            color="#e8f4f8",
            description="Perfect",
            min_comments=0,
            max_comments=0
        )
        assert tier.is_acceptable() is True
    
    def test_gold_tier_is_acceptable(self):
        """Test Gold tier is acceptable."""
        tier = QualityTier(
            level=TierLevel.GOLD,
            label="Gold",
            emoji="🥇",
            color="#fff8dc",
            description="Excellent",
            min_comments=1,
            max_comments=2
        )
        assert tier.is_acceptable() is True
    
    def test_bad_tier_is_not_acceptable(self):
        """Test Bad tier is not acceptable."""
        tier = QualityTier(
            level=TierLevel.BAD,
            label="Bad",
            emoji="⛔",
            color="#ff9999",
            description="Very High",
            min_comments=15,
            max_comments=20
        )
        assert tier.is_acceptable() is False
    
    def test_tier_label_cannot_be_empty(self):
        """Test validation fails for empty label."""
        with pytest.raises(ValueError, match="Tier label cannot be empty"):
            QualityTier(
                level=TierLevel.GOLD,
                label="",
                emoji="🥇",
                color="#fff8dc",
                description="Excellent",
                min_comments=1,
                max_comments=2
            )
    
    def test_tier_min_comments_cannot_be_negative(self):
        """Test validation fails for negative min_comments."""
        with pytest.raises(ValueError, match="Min comments cannot be negative"):
            QualityTier(
                level=TierLevel.GOLD,
                label="Gold",
                emoji="🥇",
                color="#fff8dc",
                description="Excellent",
                min_comments=-1,
                max_comments=2
            )
    
    def test_tier_max_less_than_min_fails(self):
        """Test validation fails when max < min."""
        with pytest.raises(ValueError, match="Max comments.*must be.*min"):
            QualityTier(
                level=TierLevel.GOLD,
                label="Gold",
                emoji="🥇",
                color="#fff8dc",
                description="Excellent",
                min_comments=5,
                max_comments=2
            )

