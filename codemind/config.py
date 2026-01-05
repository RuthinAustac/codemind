"""
Configuration management for CodeMind
Handles API keys, paths, and settings securely
"""
import os
import json
from pathlib import Path

class Config:
    """Centralized configuration management"""
    
    def __init__(self):
        self.config_dir = Path.home() / ".codemind"
        self.config_file = self.config_dir / "config.json"
        self.db_path = self.config_dir / "codemind.db"
        
        # Create config directory if it doesn't exist
        self.config_dir.mkdir(exist_ok=True)
        
        # Load or create config
        self.settings = self._load_config()
    
    def _load_config(self):
        """Load configuration from file or create default"""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                return json.load(f)
        else:
            # Default configuration
            default_config = {
                "gemini_api_key": "",
                "watched_directories": [],
                "git_repos": [],
                "indexing_enabled": True,
                "auto_commit_messages": False,
                "max_file_size_mb": 1,
                "ignored_extensions": [".pyc", ".class", ".o", ".exe", ".dll"],
                "ignored_dirs": ["node_modules", "__pycache__", ".git", "venv", "env"]
            }
            self._save_config(default_config)
            return default_config
    
    def _save_config(self, config):
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(config, indent=4, fp=f)
    
    def get(self, key, default=None):
        """Get configuration value"""
        return self.settings.get(key, default)
    
    def set(self, key, value):
        """Set configuration value"""
        self.settings[key] = value
        self._save_config(self.settings)
    
    def add_watched_directory(self, path):
        """Add a directory to watch"""
        path = str(Path(path).resolve())
        if path not in self.settings["watched_directories"]:
            self.settings["watched_directories"].append(path)
            self._save_config(self.settings)
            return True
        return False
    
    def add_git_repo(self, path):
        """Add a git repository to monitor"""
        path = str(Path(path).resolve())
        if path not in self.settings["git_repos"]:
            self.settings["git_repos"].append(path)
            self._save_config(self.settings)
            return True
        return False
    
    def get_api_key(self):
        """Get Gemini API key"""
        key = self.settings.get("gemini_api_key", "")
        if not key:
            key = os.getenv("GEMINI_API_KEY", "")
        return key
    
    def set_api_key(self, key):
        """Set Gemini API key"""
        self.set("gemini_api_key", key)

# Global config instance
config = Config()
