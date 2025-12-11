"""
User Data Manager - Organizes data in user-specific folders.
"""

from pathlib import Path
import json
from datetime import datetime
from typing import Dict, List, Optional, Any


class UserDataManager:
    """Manages user-specific data in organized folder structure."""
    
    def __init__(self, base_dir: str = 'data'):
        """
        Initialize UserDataManager.
        
        Args:
            base_dir: Base directory for user data (default: 'data')
        """
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(exist_ok=True)
    
    def get_user_dir(self, username: str) -> Path:
        """
        Get or create user-specific directory.
        
        Args:
            username: GitHub username
            
        Returns:
            Path to user directory
        """
        user_dir = self.base_dir / username
        user_dir.mkdir(exist_ok=True)
        return user_dir
    
    def save_raw_comments(
        self, 
        username: str, 
        comments: List[Dict], 
        metadata: Optional[Dict] = None
    ) -> Path:
        """
        Save raw fetched comments.
        
        Args:
            username: GitHub username
            comments: List of comment dictionaries
            metadata: Optional metadata (period, PR count, etc.)
            
        Returns:
            Path to saved file
        """
        user_dir = self.get_user_dir(username)
        
        # Save comments
        file_path = user_dir / 'raw_comments.json'
        with open(file_path, 'w') as f:
            json.dump(comments, f, indent=2)
        
        # Save metadata
        if metadata:
            self._save_metadata(username, metadata)
        
        return file_path
    
    def save_analyzed_comments(
        self, 
        username: str, 
        analyzed_data: Dict
    ) -> Path:
        """
        Save analyzed/filtered comments.
        
        Args:
            username: GitHub username
            analyzed_data: Dictionary with 'valid', 'ignored', 'stats'
            
        Returns:
            Path to saved file
        """
        user_dir = self.get_user_dir(username)
        
        file_path = user_dir / 'analyzed_comments.json'
        with open(file_path, 'w') as f:
            json.dump(analyzed_data, f, indent=2)
        
        return file_path
    
    def save_coding_guide(
        self, 
        username: str, 
        guide_data: Dict
    ) -> Path:
        """
        Save coding guide data.
        
        Args:
            username: GitHub username
            guide_data: Categorized comments and stats
            
        Returns:
            Path to saved file
        """
        user_dir = self.get_user_dir(username)
        
        file_path = user_dir / 'coding_guide_data.json'
        with open(file_path, 'w') as f:
            json.dump(guide_data, f, indent=2)
        
        return file_path
    
    def save_case_study(
        self, 
        username: str, 
        case_study_data: Dict
    ) -> Path:
        """
        Save case study analysis.
        
        Args:
            username: GitHub username
            case_study_data: Case study analysis
            
        Returns:
            Path to saved file
        """
        user_dir = self.get_user_dir(username)
        
        file_path = user_dir / 'case_study.json'
        with open(file_path, 'w') as f:
            json.dump(case_study_data, f, indent=2)
        
        return file_path
    
    def save_jira_tickets(
        self, 
        username: str, 
        jira_data: List[Dict]
    ) -> Path:
        """
        Save Jira tickets.
        
        Args:
            username: GitHub username (or Jira username)
            jira_data: List of Jira ticket dictionaries
            
        Returns:
            Path to saved file
        """
        user_dir = self.get_user_dir(username)
        
        file_path = user_dir / 'jira_tickets.json'
        with open(file_path, 'w') as f:
            json.dump(jira_data, f, indent=2)
        
        return file_path
    
    def load_raw_comments(self, username: str) -> List[Dict]:
        """
        Load raw comments for a user.
        
        Args:
            username: GitHub username
            
        Returns:
            List of comment dictionaries
            
        Raises:
            FileNotFoundError: If no data found for user
        """
        file_path = self.get_user_dir(username) / 'raw_comments.json'
        
        if not file_path.exists():
            raise FileNotFoundError(f"No raw comments found for {username}")
        
        with open(file_path, 'r') as f:
            return json.load(f)
    
    def load_cleaned_comments(self, username: str) -> List[Dict]:
        """
        Load CLEANED raw comments (674 for pavanduo).
        
        This is the middle ground: raw comments with basic cleaning
        (empty reviews, duplicates removed) but BEFORE quality filtering
        (keeps self-comments, bots, etc. for learning purposes).
        
        Args:
            username: GitHub username
            
        Returns:
            List of cleaned comment dictionaries
            
        Raises:
            FileNotFoundError: If no cleaned data found for user
        """
        file_path = self.get_user_dir(username) / 'cleaned_comments.json'
        
        if not file_path.exists():
            raise FileNotFoundError(
                f"No cleaned comments found for {username}. "
                f"This is the dataset after basic cleaning but before quality filtering."
            )
        
        with open(file_path, 'r') as f:
            return json.load(f)
    
    def load_analyzed_comments(self, username: str) -> Dict:
        """
        Load analyzed comments for a user.
        
        Args:
            username: GitHub username
            
        Returns:
            Dictionary with analyzed data
            
        Raises:
            FileNotFoundError: If no analyzed data found
        """
        file_path = self.get_user_dir(username) / 'analyzed_comments.json'
        
        if not file_path.exists():
            raise FileNotFoundError(f"No analyzed data found for {username}")
        
        with open(file_path, 'r') as f:
            return json.load(f)
    
    def load_coding_guide(self, username: str) -> Dict:
        """
        Load coding guide data for a user.
        
        Args:
            username: GitHub username
            
        Returns:
            Dictionary with coding guide data
            
        Raises:
            FileNotFoundError: If no coding guide found
        """
        file_path = self.get_user_dir(username) / 'coding_guide_data.json'
        
        if not file_path.exists():
            raise FileNotFoundError(f"No coding guide found for {username}")
        
        with open(file_path, 'r') as f:
            return json.load(f)
    
    def load_case_study(self, username: str) -> Dict:
        """
        Load case study for a user.
        
        Args:
            username: GitHub username
            
        Returns:
            Dictionary with case study data
            
        Raises:
            FileNotFoundError: If no case study found
        """
        file_path = self.get_user_dir(username) / 'case_study.json'
        
        if not file_path.exists():
            raise FileNotFoundError(f"No case study found for {username}")
        
        with open(file_path, 'r') as f:
            return json.load(f)
    
    def load_jira_tickets(self, username: str) -> List[Dict]:
        """
        Load Jira tickets for a user.
        
        Args:
            username: GitHub username (or Jira username)
            
        Returns:
            List of Jira ticket dictionaries
            
        Raises:
            FileNotFoundError: If no Jira data found
        """
        file_path = self.get_user_dir(username) / 'jira_tickets.json'
        
        if not file_path.exists():
            raise FileNotFoundError(f"No Jira data found for {username}")
        
        with open(file_path, 'r') as f:
            return json.load(f)
    
    def list_users(self) -> List[str]:
        """
        List all users with data.
        
        Returns:
            List of usernames
        """
        return sorted([d.name for d in self.base_dir.iterdir() if d.is_dir()])
    
    def get_user_summary(self, username: str) -> Dict[str, Any]:
        """
        Get summary of available data for a user.
        
        Args:
            username: GitHub username
            
        Returns:
            Dictionary with summary information
        """
        user_dir = self.get_user_dir(username)
        
        summary = {
            'username': username,
            'has_raw': (user_dir / 'raw_comments.json').exists(),
            'has_analyzed': (user_dir / 'analyzed_comments.json').exists(),
            'has_coding_guide': (user_dir / 'coding_guide_data.json').exists(),
            'has_case_study': (user_dir / 'case_study.json').exists(),
            'has_jira': (user_dir / 'jira_tickets.json').exists(),
        }
        
        # Add metadata if available
        metadata_path = user_dir / 'metadata.json'
        if metadata_path.exists():
            with open(metadata_path, 'r') as f:
                summary['metadata'] = json.load(f)
        
        # Add file sizes
        for key, exists in list(summary.items()):
            if key.startswith('has_') and exists:
                file_name = key.replace('has_', '').replace('_', '_') + '.json'
                if key == 'has_raw':
                    file_name = 'raw_comments.json'
                elif key == 'has_analyzed':
                    file_name = 'analyzed_comments.json'
                elif key == 'has_coding_guide':
                    file_name = 'coding_guide_data.json'
                elif key == 'has_case_study':
                    file_name = 'case_study.json'
                elif key == 'has_jira':
                    file_name = 'jira_tickets.json'
                
                file_path = user_dir / file_name
                if file_path.exists():
                    size_kb = file_path.stat().st_size / 1024
                    summary[f'{key}_size'] = f"{size_kb:.1f} KB"
        
        return summary
    
    def delete_user_data(self, username: str, confirm: bool = False) -> bool:
        """
        Delete all data for a user.
        
        Args:
            username: GitHub username
            confirm: Must be True to actually delete
            
        Returns:
            True if deleted, False otherwise
        """
        if not confirm:
            return False
        
        user_dir = self.get_user_dir(username)
        
        if user_dir.exists():
            import shutil
            shutil.rmtree(user_dir)
            return True
        
        return False
    
    def _save_metadata(self, username: str, metadata: Dict):
        """
        Save metadata (period, PR count, etc.)
        
        Args:
            username: GitHub username
            metadata: Metadata dictionary
        """
        user_dir = self.get_user_dir(username)
        
        # Add timestamp
        metadata['last_updated'] = datetime.now().isoformat()
        
        file_path = user_dir / 'metadata.json'
        with open(file_path, 'w') as f:
            json.dump(metadata, f, indent=2)

