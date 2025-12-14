"""Jira Fetcher - All methods ≤ 15 lines."""
from typing import List, Dict
from jira import JIRA
from src.exceptions import ToolkitError

class JiraFetcher:
    """Fetches Jira tickets. All methods ≤5 lines (SLAP)."""
    
    def __init__(self, email: str, api_token: str, base_url: str):
        """Initialize with Jira credentials. SLAP: create client."""
        self._create_jira_client(email, api_token, base_url)
    
    def _create_jira_client(self, email, api_token, base_url):
        """Create and store JIRA client."""
        try:
            self.jira = JIRA(server=base_url, basic_auth=(email, api_token))
        except Exception as e:
            raise ToolkitError(f"Failed to connect to Jira: {e}")
    
    def fetch_tickets(self, assignee_email: str) -> List[Dict]:
        """Fetch tickets assigned to user."""
        try:
            jql = f'assignee = "{assignee_email}" AND statusCategory != Done'
            issues = self.jira.search_issues(jql, maxResults=500, fields='*all')
            return [self._parse_ticket(issue.raw) for issue in issues]
        except Exception as e:
            raise ToolkitError(f"Failed to fetch Jira tickets: {e}")
    
    def _parse_ticket(self, ticket: Dict) -> Dict:
        """Parse Jira ticket. SLAP: get fields, build dict."""
        fields = ticket.get('fields', {})
        return self._build_ticket_dict(ticket.get('key'), fields)
    
    def _build_ticket_dict(self, key, fields):
        """Build ticket dictionary from fields."""
        return {
            'key': key,
            'summary': fields.get('summary'),
            'status': fields.get('status', {}).get('name'),
            'assignee': fields.get('assignee', {}).get('emailAddress') if fields.get('assignee') else None,
            'reporter': fields.get('reporter', {}).get('emailAddress') if fields.get('reporter') else None,
            'created': fields.get('created'),
            'updated': fields.get('updated'),
            'labels': fields.get('labels', []),
            'type': fields.get('issuetype', {}).get('name'),
            'priority': fields.get('priority', {}).get('name') if fields.get('priority') else None,
        }
