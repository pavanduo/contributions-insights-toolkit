"""Jira Fetcher - All methods ≤ 15 lines."""
from typing import List, Dict, Any
from jira import JIRA
from src.infrastructure.exceptions import ToolkitError

class JiraFetcher:
    """Fetches Jira tickets. All methods ≤5 lines (SLAP)."""
    
    def __init__(self, email: str, api_token: str, base_url: str):
        """Initialize with Jira credentials. SLAP: create client."""
        self._create_jira_client(email, api_token, base_url)
    
    def _create_jira_client(self, email: str, api_token: str, base_url: str) -> None:
        """Create and store JIRA client."""
        try:
            self.jira = JIRA(server=base_url, basic_auth=(email, api_token))
        except Exception as e:
            raise ToolkitError(f"Failed to connect to Jira: {e}")
    
    def fetch_tickets(self, assignee_email: str) -> List[Dict]:
        """Fetch tickets assigned to user. SLAP: search, parse, return."""
        issues = self._search_jira_issues(assignee_email)
        return [self._parse_ticket(issue.raw) for issue in issues]
    
    def _search_jira_issues(self, assignee_email: str) -> List[Any]:
        """Search Jira issues for assignee."""
        try:
            jql = f'assignee = "{assignee_email}" AND statusCategory != Done'
            return self.jira.search_issues(jql, maxResults=500, fields='*all')
        except Exception as e:
            raise ToolkitError(f"Failed to fetch Jira tickets: {e}")
    
    def _parse_ticket(self, ticket: Dict) -> Dict:
        """Parse Jira ticket. SLAP: get fields, build dict."""
        fields = ticket.get('fields', {})
        return self._build_ticket_dict(ticket.get('key'), fields)
    
    def _build_ticket_dict(self, key: str, fields: Any) -> Dict[str, Any]:
        """Build ticket dictionary. SLAP: build basic, add complex."""
        basic = self._build_basic_ticket_info(key, fields)
        basic.update(self._build_ticket_metadata(fields))
        return basic
    
    def _build_basic_ticket_info(self, key: str, fields: Any) -> Dict[str, Any]:
        """Build basic ticket information."""
        return {
            'key': key,
            'summary': fields.get('summary'),
            'status': fields.get('status', {}).get('name'),
            'type': fields.get('issuetype', {}).get('name'),
        }
    
    def _build_ticket_metadata(self, fields: Any) -> Dict[str, Any]:
        """Build ticket metadata."""
        return {
            'assignee': fields.get('assignee', {}).get('emailAddress') if fields.get('assignee') else None,
            'reporter': fields.get('reporter', {}).get('emailAddress') if fields.get('reporter') else None,
            'created': fields.get('created'),
            'updated': fields.get('updated'),
            'labels': fields.get('labels', []),
            'priority': fields.get('priority', {}).get('name') if fields.get('priority') else None,
        }
