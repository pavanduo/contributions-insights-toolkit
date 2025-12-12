"""
Jira Fetcher - Refactored for <15 lines per method
"""

import requests
from typing import List, Dict


class JiraFetcher:
    """Fetches Jira data. All methods < 15 lines (SLAP)."""
    
    def __init__(self, email: str, api_token: str, base_url: str):
        """Initialize with Jira credentials (all required)."""
        if not base_url or not base_url.startswith('https://'):
            raise ValueError("Jira base_url must be a valid HTTPS URL (e.g., https://your-company.atlassian.net)")
        self.email = email
        self.api_token = api_token
        self.base_url = base_url.rstrip('/')
        self.auth = (email, api_token)
    
    def fetch_tickets(self, assignee_email: str, max_results: int = 100) -> List[Dict]:
        """Fetch Jira tickets for assignee."""
        jql = f'assignee = "{assignee_email}" ORDER BY created DESC'
        return self._execute_jql_query(jql, max_results)
    
    def _execute_jql_query(self, jql: str, max_results: int) -> List[Dict]:
        """Execute JQL query."""
        url = f'{self.base_url}/rest/api/3/search'
        params = {'jql': jql, 'maxResults': max_results, 'fields': 'summary,status,assignee,reporter,created,updated,labels,issuetype,priority'}
        response = requests.get(url, auth=self.auth, params=params)
        response.raise_for_status()
        return response.json().get('issues', [])
    
    def _parse_ticket(self, issue: Dict) -> Dict:
        """Parse Jira ticket data."""
        fields = issue['fields']
        return {
            'key': issue['key'],
            'summary': fields['summary'],
            'status': fields['status']['name'],
            'assignee': fields.get('assignee', {}).get('displayName', 'Unassigned'),
            'reporter': fields.get('reporter', {}).get('displayName', 'Unknown'),
            'created': fields['created'],
            'updated': fields['updated'],
            'labels': fields.get('labels', []),
            'issue_type': fields['issuetype']['name'],
            'priority': fields.get('priority', {}).get('name', 'None')
        }
    
    def fetch_and_parse_tickets(self, assignee_email: str, max_results: int = 100) -> List[Dict]:
        """Fetch and parse tickets."""
        tickets = self.fetch_tickets(assignee_email, max_results)
        return [self._parse_ticket(ticket) for ticket in tickets]
