"""Tests for GitHub fetcher."""
import pytest
from src.infrastructure.github.github_fetcher import GitHubFetcher


class TestGitHubFetcher:
    """Test GitHub API integration."""
    
    def test_fetcher_initialization(self):
        """Test fetcher initializes with repo."""
        fetcher = GitHubFetcher(repo="owner/repo")
        assert fetcher.repo == "owner/repo"
    
    def test_invalid_repo_format(self):
        """Test error on invalid repo format."""
        with pytest.raises(ValueError):
            GitHubFetcher(repo="invalid")
    
    def test_build_gh_command(self):
        """Test GitHub CLI command building."""
        fetcher = GitHubFetcher(repo="owner/repo")
        cmd = fetcher._build_gh_command("username", 100)
        assert "owner/repo" in cmd
        assert "username" in cmd

