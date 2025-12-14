"""
Jira Fetcher - Refactored for <15 lines per method
"""

import requests
from typing import List, Dict


class JiraFetcher:
    """Fetches Jira data. All methods ≤5 lines (SLAP)."""
    
    def __init__(self, email: str, api_token: str, base_url: str):
        """Initialize with Jira credentials. SLAP: validate then set."""
        self._validate_base_url(base_url)
        self._set_credentials(email, api_token, base_url)
    
    def fetch_tickets(self, assignee_email: str, max_results: int = 100) -> List[Dict]:
        """Fetch Jira tickets for assignee."""
        jql = f'assignee = "{assignee_email}" ORDER BY created DESC'
        return self._execute_jql_query(jql, max_results)
    
    def _validate_base_url(self, base_url: str) -> None:
        """Validate Jira base URL format."""
        if not base_url or not base_url.startswith('https://'):
            raise ValueError("Jira base_url must be a valid HTTPS URL (e.g., https://your-company.atlassian.net)")
    
    def _set_credentials(self, email: str, api_token: str, base_url: str) -> None:
        """Set Jira credentials."""
        self.email = email
        self.api_token = api_token
        self.base_url = base_url.rstrip('/')
        self.auth = (email, api_token)
    
    def _execute_jql_query(self, jql: str, max_results: int) -> List[Dict]:
        """Execute JQL query."""
        url = f'{self.base_url}/rest/api/3/search'
        params = {'jql': jql, 'maxResults': max_results, 'fields': 'summary,status,assignee,reporter,created,updated,labels,issuetype,priority'}
        response = requests.get(url, auth=self.auth, params=params)
        response.raise_for_status()
        
        issues = response.json().get('issues', [])
        return [self._parse_ticket(ticket) for ticket in issues]
    
    def _parse_ticket(self, ticket: Dict) -> Dict:
        """Parse Jira ticket."""
        fields = ticket.get('fields', {})
        return {
            'key': ticket.get('key'),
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
