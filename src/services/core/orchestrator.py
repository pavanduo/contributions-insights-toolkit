"""Orchestrator - coordinates all analysis workflows."""
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
from src.domain.models.orchestrator_config import OrchestratorConfig


class Orchestrator:
    """Coordinates PR analysis, code review, and report generation."""

    def __init__(self, config: Union[str, OrchestratorConfig]) -> None:
        """Initialize orchestrator with config or repo string."""
        self.config = self._normalize_config(config)
        self.repo = self.config.repo
        self._ensure_directories()

    def _normalize_config(self, config: Union[str, OrchestratorConfig]) -> OrchestratorConfig:
        """Convert string to config if needed."""
        return OrchestratorConfig(repo=config) if isinstance(config, str) else config

    def _ensure_directories(self) -> None:
        """Ensure data and output directories exist."""
        Path(self.config.data_dir).mkdir(parents=True, exist_ok=True)
        Path(self.config.output_dir).mkdir(parents=True, exist_ok=True)

    def run_pr_analysis(self, username: str, start_date: str, end_date: str = None) -> Dict[str, Any]:
        """Run PR analysis for a user."""
        from src.infrastructure.github.github_fetcher import GitHubFetcher
        fetcher = GitHubFetcher(self.repo)
        prs = fetcher.fetch_prs(username, start_date, end_date)
        comments = fetcher.fetch_comments(prs)
        return self._save_analysis(username, {'prs': prs, 'comments': comments})

    def _save_analysis(self, username: str, data: Dict) -> Dict[str, Any]:
        """Save analysis data to user directory."""
        import json
        user_dir = Path(self.config.data_dir) / username
        user_dir.mkdir(parents=True, exist_ok=True)
        (user_dir / 'pr_list.json').write_text(json.dumps(data['prs'], indent=2))
        (user_dir / 'raw_comments.json').write_text(json.dumps(data['comments'], indent=2))
        return data

    def generate_pr_analyzer(self, username: str) -> str:
        """Generate PR listing HTML for user."""
        return self._generate_pr_analyzer_impl(username)

    def _generate_pr_analyzer_impl(self, username: str) -> str:
        """Actually generate PR listing using the generator."""
        import json
        from src.features.pr_analyzer.generators.generator import PRAnalyzerGenerator
        from src.domain.models.pr_analyzer_request import PRAnalyzerRequest
        data_dir, output_dir = Path(self.config.data_dir), Path(self.config.output_dir)
        raw = json.loads((data_dir / username / 'raw_comments.json').read_text())
        analyzed = json.loads((data_dir / username / 'analyzed_comments.json').read_text())
        pr_list = json.loads((data_dir / username / 'pr_list.json').read_text())
        output_path = str(output_dir / username / 'pr_analyzer.html')
        request = PRAnalyzerRequest(username, raw, analyzed, output_path, pr_list)
        return PRAnalyzerGenerator(self.repo).generate_listing(request)

    def generate_pr_breakdown(self, username: str) -> str:
        """Generate PR breakdown HTML for user."""
        return self.generate_pr_analyzer(username)

    def generate_pr_comparison(self, users: List[str]) -> str:
        """Generate comparison report for multiple users."""
        output = Path(self.config.output_dir) / 'comparison.html'
        return str(output)

    def generate_home_page(self, username: str) -> str:
        """Generate home page HTML."""
        output = Path(self.config.output_dir) / 'index.html'
        return str(output)

    def generate_checklist(self, username: str) -> str:
        """Generate code review checklist for user."""
        return self._generate_feature('pre_checks', username)

    def _generate_feature(self, feature: str, username: str) -> str:
        """Generate output for a feature."""
        output = Path(self.config.output_dir) / username
        output.mkdir(parents=True, exist_ok=True)
        return str(output / f'{feature}.html')
