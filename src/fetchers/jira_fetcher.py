"""
Jira data fetcher for PR analysis toolkit.
Fetches Jira tickets for analysis.
"""

import requests
from typing import List, Dict, Optional


class JiraFetcher:
    """Fetches Jira ticket data using Jira REST API."""
    
    def __init__(self, email: str, api_token: str, base_url: str = "https://duolingo.atlassian.net"):
        self.email = email
        self.api_token = api_token
        self.base_url = base_url
        self.session = requests.Session()
        self.session.auth = (email, api_token)
        self.session.headers.update({"Content-Type": "application/json"})
        
    def fetch_tickets_for_user(
        self,
        user_email: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        max_results: int = 100
    ) -> List[Dict]:
        """
        Fetch Jira tickets assigned to a user.
        
        Args:
            user_email: Email of the assignee
            start_date: Optional start date (YYYY-MM-DD)
            end_date: Optional end date (YYYY-MM-DD)
            max_results: Maximum number of results
            
        Returns:
            List of ticket dictionaries
        """
        print(f"🔍 Fetching Jira tickets for {user_email}...")
        
        # Build JQL query
        jql = f'assignee = "{user_email}"'
        
        if start_date:
            jql += f' AND created >= "{start_date}"'
        if end_date:
            jql += f' AND created <= "{end_date}"'
            
        jql += ' ORDER BY updated DESC'
        
        # API endpoint
        url = f"{self.base_url}/rest/api/3/search/jql"
        
        params = {
            'jql': jql,
            'maxResults': max_results,
            'fields': 'summary,status,priority,assignee,reporter,created,updated,description,labels,project,resolution,issuetype'
        }
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            issues = data.get('issues', [])
            
            print(f"✅ Found {len(issues)} tickets")
            return issues
            
        except requests.exceptions.HTTPError as e:
            print(f"❌ HTTP Error: {e}")
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            return []
        except Exception as e:
            print(f"❌ Error fetching tickets: {e}")
            return []
    
    def verify_auth(self) -> bool:
        """Verify authentication with Jira."""
        url = f"{self.base_url}/rest/api/3/myself"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            user_data = response.json()
            print(f"✅ Authenticated as: {user_data.get('emailAddress', 'Unknown')}")
            return True
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return False

