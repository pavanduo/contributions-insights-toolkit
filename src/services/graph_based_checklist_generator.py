"""
Graph-Based Checklist Generator using Graph Theory.

Model:
- Purple Nodes: Reviewers (comment authors)
- Blue Nodes: Code Snippets (actual code being reviewed)
- Edges: Comments (purple → blue)
- Forests: Multiple comments on same code snippet
- Simple Paths: Single comment on code snippet

Process:
1. Fetch actual PR diffs from GitHub
2. Extract code snippets for each comment
3. Build graph (reviewers → code snippets)
4. Identify forests vs simple paths
5. Generate high-quality advice from each component
"""
import re
import hashlib
from collections import defaultdict
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set, Tuple
from pathlib import Path


@dataclass
class CodeSnippet:
    """Blue Node: Actual code being reviewed."""
    pr_number: int
    file_path: str
    start_line: int
    end_line: int
    content: str  # The actual code
    content_hash: str  # Unique identifier
    
    @staticmethod
    def create(pr_number: int, file_path: str, start_line: int, end_line: int, content: str):
        """Create code snippet with hash."""
        content_hash = hashlib.md5(f"{pr_number}:{file_path}:{content}".encode()).hexdigest()[:12]
        return CodeSnippet(pr_number, file_path, start_line, end_line, content, content_hash)


@dataclass
class Reviewer:
    """Purple Node: Comment author."""
    username: str
    is_author: bool  # True if this is the PR author (self-review)


@dataclass
class CommentEdge:
    """Edge: Comment connecting reviewer to code snippet."""
    reviewer: Reviewer
    code_snippet: CodeSnippet
    comment_text: str
    timestamp: str
    thread_position: int  # Position in discussion thread


@dataclass
class Forest:
    """Multiple comments on same code snippet (discussion/debate)."""
    code_snippet: CodeSnippet
    edges: List[CommentEdge]
    
    @property
    def reviewer_count(self) -> int:
        return len(set(e.reviewer.username for e in self.edges))
    
    @property
    def is_discussion(self) -> bool:
        """True if multiple reviewers (indicates discussion/debate)."""
        return self.reviewer_count > 1
    
    @property
    def combined_text(self) -> str:
        """All comments combined in chronological order."""
        sorted_edges = sorted(self.edges, key=lambda e: (e.thread_position, e.timestamp))
        return "\n\n".join(f"[{e.reviewer.username}]: {e.comment_text}" for e in sorted_edges)


@dataclass
class SimplePath:
    """Single comment on code snippet (direct advice)."""
    code_snippet: CodeSnippet
    edge: CommentEdge


@dataclass
class ChecklistAdvice:
    """Final advice item extracted from graph component."""
    advice: str  # Clear, actionable advice
    what: str
    why: str
    how: str
    
    # Supporting data
    code_example: str
    category: str
    pr_numbers: List[int]
    occurrences: int  # Number of comments
    confidence: str
    
    # Graph metadata
    component_type: str  # "FOREST" or "SIMPLE_PATH"
    reviewer_count: int


class GraphBasedChecklistGenerator:
    """Generates checklist using graph theory approach."""
    
    def __init__(self, github_token: Optional[str] = None, anthropic_api_key: Optional[str] = None):
        """
        Initialize generator.
        
        Args:
            github_token: GitHub personal access token for API calls
            anthropic_api_key: Anthropic API key for LLM analysis
        """
        self.github_token = github_token or self._get_github_token()
        self.github_fetcher = None  # Will initialize if needed
        
        # Initialize LLM analyzer
        from src.services.llm_code_analyzer import LLMCodeAnalyzer
        self.llm_analyzer = LLMCodeAnalyzer(api_key=anthropic_api_key)
    
    def _get_github_token(self) -> Optional[str]:
        """Get GitHub token from environment."""
        import os
        return os.environ.get('GITHUB_TOKEN')
    
    def generate_checklist(self, comments: List[Dict]) -> List[ChecklistAdvice]:
        """
        Generate checklist using graph theory approach.
        
        Process:
        1. Fetch PR diffs for all unique PRs
        2. Extract code snippets for each comment
        3. Build graph (reviewers → code snippets)
        4. Identify forests and simple paths
        5. Generate advice from each component
        """
        print(f"🔍 Analyzing {len(comments)} comments using graph theory...")
        
        # Phase 1: Fetch PR diffs and extract code snippets
        print("\n📥 Phase 1: Fetching PR diffs and extracting code snippets...")
        edges = self._build_edges_with_code(comments)
        print(f"   ✅ Built {len(edges)} edges with actual code context")
        
        # Phase 2: Build graph and identify components
        print("\n🌲 Phase 2: Building graph and identifying forests/paths...")
        forests, simple_paths = self._identify_graph_components(edges)
        print(f"   🌳 Found {len(forests)} forests (discussions)")
        print(f"   → Found {len(simple_paths)} simple paths (direct advice)")
        
        # Phase 3: Generate advice from each component
        print("\n💡 Phase 3: Generating high-quality advice...")
        advice_list = []
        
        # Process forests (higher priority - complex discussions)
        for i, forest in enumerate(forests, 1):
            if i % 10 == 0:
                print(f"   Processed {i}/{len(forests)} forests...")
            advice = self._analyze_forest(forest)
            if advice:
                advice_list.append(advice)
        
        # Process simple paths
        for i, path in enumerate(simple_paths, 1):
            if i % 50 == 0:
                print(f"   Processed {i}/{len(simple_paths)} simple paths...")
            advice = self._analyze_simple_path(path)
            if advice:
                advice_list.append(advice)
        
        print(f"\n✅ Generated {len(advice_list)} high-quality advice items")
        return advice_list
    
    def _build_edges_with_code(self, comments: List[Dict]) -> List[CommentEdge]:
        """
        Build edges with actual code snippets from PR diffs.
        
        For each comment:
        1. Fetch PR diff
        2. Extract code snippet at comment's line numbers
        3. Create edge connecting reviewer to code snippet
        """
        # Initialize GitHub fetcher if we have token
        if self.github_token:
            from src.fetchers.github_fetcher import GitHubFetcher
            self.github_fetcher = GitHubFetcher(repo='duolingo/duolingo-android')
        
        # Group comments by PR to minimize API calls
        by_pr = defaultdict(list)
        for comment in comments:
            pr_num = comment.get('pr_number', 0)
            if pr_num:
                by_pr[pr_num].append(comment)
        
        edges = []
        total_prs = len(by_pr)
        
        for i, (pr_num, pr_comments) in enumerate(by_pr.items(), 1):
            print(f"   Processing PR #{pr_num} ({i}/{total_prs})...")
            
            # Fetch PR diff
            pr_diff = self._fetch_pr_diff(pr_num)
            
            # Extract code snippets for each comment
            for comment in pr_comments:
                edge = self._create_edge_from_comment(comment, pr_diff)
                if edge:
                    edges.append(edge)
        
        return edges
    
    def _fetch_pr_diff(self, pr_number: int) -> Dict[str, str]:
        """
        Fetch PR diff from GitHub.
        
        Returns: Dict[file_path, diff_content]
        """
        if not self.github_fetcher:
            # Fallback: Try to load from local data if available
            return {}
        
        try:
            # Use GitHub CLI to fetch PR diff
            diff_by_file = self.github_fetcher.fetch_pr_files(pr_number)
            return diff_by_file
        except Exception as e:
            print(f"   ⚠️  Failed to fetch PR #{pr_number} diff: {e}")
            return {}
    
    def _create_edge_from_comment(self, comment: Dict, pr_diff: Dict[str, str]) -> Optional[CommentEdge]:
        """Create edge with actual code snippet extracted from diff."""
        # Extract comment metadata
        pr_number = comment.get('pr_number', 0)
        file_path = comment.get('file_path', comment.get('path', ''))
        comment_text = comment.get('body', '')
        author = comment.get('user', {}).get('login', 'unknown')
        pr_author = comment.get('pr_author', '')
        timestamp = comment.get('created_at', '')
        
        # Check if this is self-review
        is_author = (author == pr_author)
        
        reviewer = Reviewer(username=author, is_author=is_author)
        
        # Try to extract code snippet from diff
        code_snippet = self._extract_code_snippet_from_diff(
            comment, pr_diff, pr_number, file_path
        )
        
        # If no code from diff, try to extract from comment itself
        if not code_snippet:
            code_snippet = self._extract_code_snippet_from_comment(
                comment, pr_number, file_path
            )
        
        if not code_snippet:
            # Skip comments without identifiable code context
            return None
        
        # Determine thread position (0 if no thread info)
        thread_position = comment.get('position', 0) or 0
        
        return CommentEdge(
            reviewer=reviewer,
            code_snippet=code_snippet,
            comment_text=comment_text,
            timestamp=timestamp,
            thread_position=thread_position
        )
    
    def _extract_code_snippet_from_diff(
        self,
        comment: Dict,
        pr_diff: Dict[str, str],
        pr_number: int,
        file_path: str
    ) -> Optional[CodeSnippet]:
        """Extract actual code from PR diff at comment's line numbers."""
        if not pr_diff or file_path not in pr_diff:
            return None
        
        diff_content = pr_diff[file_path]
        
        # Get line information from comment
        line = comment.get('line') or comment.get('original_line')
        start_line = comment.get('start_line') or line
        
        if not line:
            return None
        
        # Parse diff to extract code at specified lines
        # Diff format: @@ -start,count +start,count @@
        code_lines = []
        current_line = 0
        in_target_range = False
        
        for diff_line in diff_content.split('\n'):
            # Check for hunk header
            hunk_match = re.match(r'@@ -\d+,?\d* \+(\d+),?\d* @@', diff_line)
            if hunk_match:
                current_line = int(hunk_match.group(1))
                continue
            
            # Track line numbers
            if diff_line.startswith('+'):
                # Added line
                if start_line and line and start_line <= current_line <= line:
                    code_lines.append(diff_line[1:])  # Remove '+'
                current_line += 1
            elif diff_line.startswith('-'):
                # Deleted line - include in context
                if start_line and line and start_line <= current_line <= line:
                    code_lines.append(diff_line[1:])  # Remove '-'
            elif diff_line.startswith(' '):
                # Context line
                if start_line and line and start_line <= current_line <= line:
                    code_lines.append(diff_line[1:])  # Remove ' '
                current_line += 1
        
        if code_lines:
            code_content = '\n'.join(code_lines)
            return CodeSnippet.create(
                pr_number=pr_number,
                file_path=file_path,
                start_line=start_line or line,
                end_line=line,
                content=code_content
            )
        
        return None
    
    def _extract_code_snippet_from_comment(
        self,
        comment: Dict,
        pr_number: int,
        file_path: str
    ) -> Optional[CodeSnippet]:
        """Fallback: Extract code from comment text if diff not available."""
        body = comment.get('body', '')
        
        # Extract code blocks from comment
        code_blocks = re.findall(r'```[\w]*\n(.*?)```', body, re.DOTALL)
        if code_blocks:
            code_content = code_blocks[0].strip()
            return CodeSnippet.create(
                pr_number=pr_number,
                file_path=file_path,
                start_line=0,
                end_line=0,
                content=code_content
            )
        
        # Extract inline code
        inline_codes = re.findall(r'`([^`]+)`', body)
        if inline_codes:
            # Use the longest inline code as snippet
            code_content = max(inline_codes, key=len)
            if len(code_content) > 5:  # Minimum length
                return CodeSnippet.create(
                    pr_number=pr_number,
                    file_path=file_path,
                    start_line=0,
                    end_line=0,
                    content=code_content
                )
        
        return None
    
    def _identify_graph_components(
        self,
        edges: List[CommentEdge]
    ) -> Tuple[List[Forest], List[SimplePath]]:
        """
        Identify forests (multiple edges to same code) and simple paths.
        
        Group edges by code snippet hash to find forests.
        """
        # Group edges by code snippet
        by_code = defaultdict(list)
        for edge in edges:
            by_code[edge.code_snippet.content_hash].append(edge)
        
        forests = []
        simple_paths = []
        
        for code_hash, edges_list in by_code.items():
            if len(edges_list) > 1:
                # Forest: Multiple comments on same code
                forest = Forest(
                    code_snippet=edges_list[0].code_snippet,
                    edges=edges_list
                )
                forests.append(forest)
            else:
                # Simple path: Single comment
                simple_path = SimplePath(
                    code_snippet=edges_list[0].code_snippet,
                    edge=edges_list[0]
                )
                simple_paths.append(simple_path)
        
        return forests, simple_paths
    
    def _analyze_forest(self, forest: Forest) -> Optional[ChecklistAdvice]:
        """
        Analyze a forest (discussion on same code) to extract essence using LLM.
        
        This is where we synthesize multiple viewpoints into ONE advice.
        """
        # Parse discussion_text to extract [(reviewer, comment), ...]
        comments = []
        for edge in forest.edges:
            comments.append((edge.reviewer.username, edge.comment_text))
        
        code_content = forest.code_snippet.content
        
        # Use LLM to synthesize discussion
        result = self.llm_analyzer.analyze_discussion(
            comments=comments,
            code_snippet=code_content,
            file_path=forest.code_snippet.file_path,
            pr_title=""
        )
        
        if not result:
            return None
        
        return ChecklistAdvice(
            advice=result['advice'],
            what=result['what'],
            why=result['why'],
            how=result['how'],
            code_example=code_content,
            category=result['category'],
            pr_numbers=[forest.code_snippet.pr_number],
            occurrences=len(forest.edges),
            confidence=result['confidence'],
            component_type="FOREST",
            reviewer_count=forest.reviewer_count
        )
    
    def _analyze_simple_path(self, path: SimplePath) -> Optional[ChecklistAdvice]:
        """
        Analyze a simple path (single comment on code) to extract advice using LLM.
        
        With actual code context, LLM can understand "just remove it" type comments.
        """
        comment_text = path.edge.comment_text
        code_content = path.code_snippet.content
        
        # Use LLM to analyze comment + code
        result = self.llm_analyzer.analyze_single_comment(
            comment_text=comment_text,
            code_snippet=code_content,
            file_path=path.code_snippet.file_path,
            pr_title=""
        )
        
        if not result:
            return None
        
        return ChecklistAdvice(
            advice=result['advice'],
            what=result['what'],
            why=result['why'],
            how=result['how'],
            code_example=code_content,
            category=result['category'],
            pr_numbers=[path.code_snippet.pr_number],
            occurrences=1,
            confidence=result['confidence'],
            component_type="SIMPLE_PATH",
            reviewer_count=1
        )
    
