"""GraphQL query builder (≤100 lines)."""


def build_pr_graphql_query(repo, pr_number) -> Any:
    """Build GraphQL query for PR data."""
    owner, repo_name = repo.split('/')
    fragments = _build_fragments()
    return _format_query(owner, repo_name, pr_number, fragments)


def _build_fragments() -> Any:
    """Build GraphQL query fragments."""
    class _Fragments:
        reviews = 'reviews(first: 100) { nodes { author { login } body createdAt commit { oid } url } }'
        threads = 'reviewThreads(first: 100) { nodes { comments(first: 100) { nodes { author { login } body createdAt path line originalCommit { oid } url } } } }'
        comments = 'comments(first: 100) { nodes { author { login } body createdAt url } }'
    return _Fragments()


def _format_query(owner, repo_name, pr_number, fragments) -> Any:
    """Format complete GraphQL query."""
    return f'''query {{
  repository(owner: "{owner}", name: "{repo_name}") {{
    pullRequest(number: {pr_number}) {{
      {fragments.reviews}
      {fragments.threads}
      {fragments.comments}
    }}
  }}
}}'''
