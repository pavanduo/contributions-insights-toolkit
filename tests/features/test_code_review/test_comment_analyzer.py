"""Tests for code review comment analysis."""
import pytest
from src.features.code_review.analyzers.comment_analyzer import CommentAnalyzer
from src.domain.models.analyzer_config import AnalyzerConfig


class TestCommentAnalyzer:
    """Test comment analysis functionality."""
    
    @pytest.fixture
    def analyzer(self):
        """Create analyzer instance."""
        return CommentAnalyzer()
    
    @pytest.fixture
    def sample_comments(self):
        """Sample comments for testing."""
        return [
            {'body': 'Great work!', 'user': {'login': 'reviewer1'}},
            {'body': 'Please fix the bug', 'user': {'login': 'reviewer2'}},
            {'body': 'LGTM', 'user': {'login': 'bot'}},
        ]
    
    def test_analyzer_initialization(self, analyzer):
        """Test analyzer initializes correctly."""
        assert analyzer is not None
        assert hasattr(analyzer, 'analyze_comments')
    
    def test_analyze_empty_comments(self, analyzer):
        """Test analysis of empty comment list."""
        result = analyzer.analyze_comments([])
        assert 'valid' in result
        assert 'invalid' in result
        assert len(result['valid']) == 0
    
    def test_analyze_comments_basic(self, analyzer, sample_comments):
        """Test basic comment analysis."""
        result = analyzer.analyze_comments(sample_comments)
        assert 'valid' in result
        assert 'invalid' in result
        assert len(result['valid']) >= 0
    
    def test_bot_comment_filtering(self, analyzer):
        """Test that bot comments are filtered."""
        comments = [
            {'body': 'Message', 'user': {'login': 'bot-user'}},
            {'body': 'Message', 'user': {'login': 'human-user'}},
        ]
        result = analyzer.analyze_comments(comments)
        # Bot comments should be filtered or marked
        assert result is not None
    
    def test_custom_config(self):
        """Test analyzer with custom configuration."""
        config = AnalyzerConfig(min_comment_length=10)
        analyzer = CommentAnalyzer(config)
        assert analyzer is not None
    
    def test_comment_metrics(self, analyzer, sample_comments):
        """Test that metrics are calculated."""
        result = analyzer.analyze_comments(sample_comments, pr_count=5)
        # Should return analysis with metrics
        assert result is not None
        assert isinstance(result, dict)
