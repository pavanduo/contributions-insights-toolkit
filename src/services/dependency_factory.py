"""Dependency Factory - Creates default dependencies for Orchestrator"""

class DependencyFactory:
    """Creates default dependencies (Factory Pattern)."""
    
    @staticmethod
    def create_fetcher(repo) -> "GitHubFetcher":
        """Create GitHub fetcher."""
        from src.fetchers.github_fetcher import GitHubFetcher
        return GitHubFetcher(repo)
    
    @staticmethod
    def create_analyzer() -> "CommentAnalyzer":
        """Create comment analyzer."""
        from src.analyzers.comment_analyzer import CommentAnalyzer
        return CommentAnalyzer()
    
    @staticmethod
    def create_pr_generator(repo) -> "PRBreakdownGenerator":
        """Create PR breakdown generator."""
        from src.generators.pr_breakdown import PRBreakdownGenerator
        return PRBreakdownGenerator(repo)
    
    @staticmethod
    def create_review_generator() -> "CodeReviewAnalysisGenerator":
        """Create code review generator."""
        from src.generators.code_review import CodeReviewAnalysisGenerator
        return CodeReviewAnalysisGenerator()
    
    @staticmethod
    def create_comparison_generator(data_dir) -> "ComparisonGenerator":
        """Create comparison generator."""
        from src.generators.comparison import ComparisonGenerator
        return ComparisonGenerator(data_dir)
    
    @staticmethod
    def create_home_generator(output_dir) -> "HomeGenerator":
        """Create home page generator."""
        from src.generators.home_generator import HomeGenerator
        return HomeGenerator(output_dir)
    
    @staticmethod
    def create_jira_fetcher(email, api_token, base_url) -> "JiraFetcher":
        """Create Jira fetcher."""
        from src.fetchers.jira_fetcher import JiraFetcher
        return JiraFetcher(email, api_token, base_url)
    
    @staticmethod
    def create_jira_comparison_generator(data_dir) -> "JiraComparisonGenerator":
        """Create Jira comparison generator."""
        from src.generators.jira_comparison_generator import JiraComparisonGenerator
        return JiraComparisonGenerator(data_dir)
    
    @staticmethod
    def create_multi_engineer_generator(data_dir) -> "MultiEngineerComparisonGenerator":
        """Create multi-engineer comparison generator."""
        from src.generators.multi_engineer_comparison_generator import MultiEngineerComparisonGenerator
        return MultiEngineerComparisonGenerator(data_dir)
