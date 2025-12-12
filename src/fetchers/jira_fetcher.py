"""
Jira Fetcher - Refactored for <15 lines per method
"""

import requests
from typing import List, Dict, Optional


class JiraFetcher:
    """Fetches Jira data. All methods < 15 lines (SLAP)."""
    
    def __init__(self, email: str, api_token: str, base_url: str = "https://duolingo.atlassian.net"):
        """Initialize Jira client."""
        self.email = email
        self.api_token = api_token
        self.base_url = base_url
        self.session = self._create_session(email, api_token)
    
    def fetch_tickets_for_user(self, user_email: str, start_date: Optional[str] = None, end_date: Optional[str] = None, max_results: int = 100) -> List[Dict]:
        """Fetch Jira tickets for user."""
        print(f"🔍 Fetching Jira tickets for {user_email}...")
        
        jql = self._build_jql(user_email, start_date, end_date)
        params = self._build_params(jql, max_results)
        issues = self._fetch_issues(params)
        
        print(f"✅ Found {len(issues)} tickets")
        return issues
    
    def verify_auth(self) -> bool:
        """Verify authentication."""
        try:
            response = self.session.get(f"{self.base_url}/rest/api/3/myself")
            response.raise_for_status()
            user_data = response.json()
            print(f"✅ Authenticated as: {user_data.get('emailAddress', 'Unknown')}")
            return True
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return False
    
    # Helper methods (each < 15 lines)
    
    def _create_session(self, email: str, api_token: str) -> requests.Session:
        """Create authenticated session."""
        session = requests.Session()
        session.auth = (email, api_token)
        session.headers.update({"Content-Type": "application/json"})
        return session
    
    def _build_jql(self, user_email: str, start_date: Optional[str], end_date: Optional[str]) -> str:
        """Build JQL query."""
        jql = f'assignee = "{user_email}"'
        if start_date:
            jql += f' AND created >= "{start_date}"'
        if end_date:
            jql += f' AND created <= "{end_date}"'
        return jql + ' ORDER BY updated DESC'
    
    def _build_params(self, jql: str, max_results: int) -> Dict:
        """Build API request params."""
        return {
            'jql': jql,
            'maxResults': max_results,
            'fields': 'summary,status,priority,assignee,reporter,created,updated,description,labels,project,resolution,issuetype'
        }
    
    def _fetch_issues(self, params: Dict) -> List[Dict]:
        """Fetch issues from API."""
        url = f"{self.base_url}/rest/api/3/search/jql"
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            return response.json().get('issues', [])
        except requests.exceptions.HTTPError as e:
            print(f"❌ HTTP Error: {e} (Status: {response.status_code})")
            return []
        except Exception as e:
            print(f"❌ Error fetching tickets: {e}")
            return []
