"""
Git Integration for CodeMind
Monitors git repos and assists with commits
"""
import os
import subprocess
from pathlib import Path
from typing import List, Tuple, Optional
from config import config
from database import db
from ai_engine import ai

class GitAssistant:
    """Git repository monitoring and assistance"""
    
    def __init__(self):
        self.repos = config.get('git_repos', [])
    
    def is_git_repo(self, path: str) -> bool:
        """Check if path is a git repository"""
        return (Path(path) / '.git').exists()
    
    def get_git_status(self, repo_path: str) -> Tuple[List[str], List[str], List[str]]:
        """
        Get git status
        Returns: (modified_files, new_files, deleted_files)
        """
        try:
            os.chdir(repo_path)
            
            # Get status
            result = subprocess.run(
                ['git', 'status', '--porcelain'],
                capture_output=True,
                text=True,
                check=True
            )
            
            modified = []
            new = []
            deleted = []
            
            for line in result.stdout.split('\n'):
                if not line.strip():
                    continue
                
                status = line[:2]
                filepath = line[3:].strip()
                
                if 'M' in status:
                    modified.append(filepath)
                elif 'A' in status or '?' in status:
                    new.append(filepath)
                elif 'D' in status:
                    deleted.append(filepath)
            
            return modified, new, deleted
        
        except subprocess.CalledProcessError as e:
            print(f"❌ Git error: {e}")
            return [], [], []
    
    def get_git_diff(self, repo_path: str, staged: bool = False) -> str:
        """Get git diff"""
        try:
            os.chdir(repo_path)
            
            cmd = ['git', 'diff']
            if staged:
                cmd.append('--staged')
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            
            return result.stdout
        
        except subprocess.CalledProcessError:
            return ""
    
    def get_staged_files(self, repo_path: str) -> List[str]:
        """Get list of staged files"""
        try:
            os.chdir(repo_path)
            
            result = subprocess.run(
                ['git', 'diff', '--staged', '--name-only'],
                capture_output=True,
                text=True,
                check=True
            )
            
            return [f.strip() for f in result.stdout.split('\n') if f.strip()]
        
        except subprocess.CalledProcessError:
            return []
    
    def generate_commit_message(self, repo_path: str) -> Optional[str]:
        """Generate AI-powered commit message"""
        if not ai.enabled:
            return None
        
        # Get staged changes
        diff = self.get_git_diff(repo_path, staged=True)
        files = self.get_staged_files(repo_path)
        
        if not diff and not files:
            return None
        
        # Generate message
        message = ai.generate_commit_message(diff, files)
        
        # Save to database
        db.save_git_commit(
            repo_path=repo_path,
            files_changed=files,
            ai_message=message
        )
        
        return message
    
    def review_changes(self, repo_path: str) -> dict:
        """Review uncommitted changes"""
        if not ai.enabled:
            return {"error": "AI features disabled"}
        
        diff = self.get_git_diff(repo_path, staged=False)
        
        if not diff:
            return {"message": "No changes to review"}
        
        prompt = f"""Review these git changes and provide feedback:

```diff
{diff[:3000]}
```

Analyze:
1. Quality of changes
2. Potential issues
3. Suggestions for improvement
4. Whether changes should be split into multiple commits

Be concise and actionable.
"""
        
        review = ai.chat(prompt)
        
        return {"review": review, "diff_size": len(diff)}
    
    def suggest_commit_split(self, repo_path: str) -> dict:
        """Suggest how to split large commits"""
        if not ai.enabled:
            return {"error": "AI features disabled"}
        
        modified, new, deleted = self.get_git_status(repo_path)
        all_files = modified + new + deleted
        
        if len(all_files) < 5:
            return {"suggestion": "Commit size is reasonable, no split needed"}
        
        prompt = f"""These files are being changed in a single commit:

Modified: {', '.join(modified)}
New: {', '.join(new)}
Deleted: {', '.join(deleted)}

Suggest how to logically split these into multiple commits for better git history.
Provide a list of commit groups with their descriptions.
"""
        
        suggestion = ai.chat(prompt)
        
        return {"suggestion": suggestion, "total_files": len(all_files)}
    
    def auto_commit(self, repo_path: str, message: str = None) -> bool:
        """Automatically commit with AI-generated message"""
        try:
            os.chdir(repo_path)
            
            # Stage all changes
            subprocess.run(['git', 'add', '-A'], check=True)
            
            # Generate message if not provided
            if not message:
                message = self.generate_commit_message(repo_path)
                if not message:
                    message = "chore: update files"
            
            # Commit
            subprocess.run(['git', 'commit', '-m', message], check=True)
            
            print(f"✅ Committed with message: {message}")
            
            # Save to database
            files = self.get_staged_files(repo_path)
            db.save_git_commit(
                repo_path=repo_path,
                files_changed=files,
                commit_message=message,
                ai_message=message
            )
            
            return True
        
        except subprocess.CalledProcessError as e:
            print(f"❌ Commit failed: {e}")
            return False
    
    def get_commit_history(self, repo_path: str, limit: int = 10) -> List[dict]:
        """Get recent commit history"""
        try:
            os.chdir(repo_path)
            
            result = subprocess.run(
                ['git', 'log', f'-{limit}', '--pretty=format:%H|%s|%an|%ar'],
                capture_output=True,
                text=True,
                check=True
            )
            
            commits = []
            for line in result.stdout.split('\n'):
                if not line.strip():
                    continue
                
                parts = line.split('|')
                if len(parts) >= 4:
                    commits.append({
                        'hash': parts[0],
                        'message': parts[1],
                        'author': parts[2],
                        'date': parts[3]
                    })
            
            return commits
        
        except subprocess.CalledProcessError:
            return []
    
    def compare_with_remote(self, repo_path: str) -> dict:
        """Compare local changes with remote"""
        try:
            os.chdir(repo_path)
            
            # Fetch latest
            subprocess.run(['git', 'fetch'], check=True, capture_output=True)
            
            # Get ahead/behind count
            result = subprocess.run(
                ['git', 'rev-list', '--left-right', '--count', 'HEAD...@{u}'],
                capture_output=True,
                text=True,
                check=True
            )
            
            ahead, behind = result.stdout.strip().split('\t')
            
            return {
                'ahead': int(ahead),
                'behind': int(behind),
                'status': 'synced' if ahead == '0' and behind == '0' else 'diverged'
            }
        
        except subprocess.CalledProcessError:
            return {'error': 'Unable to compare with remote'}

# Global git assistant
git_assistant = GitAssistant()
