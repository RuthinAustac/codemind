"""
Code Indexer for CodeMind
Watches directories and indexes code files
"""
import os
import time
import threading
from pathlib import Path
from typing import Set, Optional
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileModifiedEvent, FileCreatedEvent
from config import config
from database import db
from ai_engine import ai

class CodeIndexer(FileSystemEventHandler):
    """Handles file system events and indexes code"""
    
    # Supported language extensions
    LANGUAGE_MAP = {
        '.py': 'Python',
        '.java': 'Java',
        '.cpp': 'C++',
        '.c': 'C',
        '.js': 'JavaScript',
        '.ts': 'TypeScript',
        '.jsx': 'React',
        '.tsx': 'React',
        '.go': 'Go',
        '.rs': 'Rust',
        '.rb': 'Ruby',
        '.php': 'PHP',
        '.swift': 'Swift',
        '.kt': 'Kotlin',
        '.cs': 'C#',
        '.html': 'HTML',
        '.css': 'CSS',
        '.sql': 'SQL',
        '.sh': 'Shell',
        '.md': 'Markdown',
    }
    
    def __init__(self):
        self.indexed_files: Set[str] = set()
        self.processing_lock = threading.Lock()
        self.last_processed = {}  # Track last processing time to avoid duplicates
        self.debounce_time = 2  # seconds
    
    def should_process_file(self, filepath: str) -> bool:
        """Check if file should be processed"""
        path = Path(filepath)
        
        # Check if file exists
        if not path.exists() or not path.is_file():
            return False
        
        # Check extension
        if path.suffix not in self.LANGUAGE_MAP:
            return False
        
        # Check ignored directories
        ignored_dirs = config.get('ignored_dirs', [])
        for ignored in ignored_dirs:
            if ignored in str(path):
                return False
        
        # Check ignored extensions
        ignored_exts = config.get('ignored_extensions', [])
        if path.suffix in ignored_exts:
            return False
        
        # Check file size
        max_size_mb = config.get('max_file_size_mb', 1)
        if path.stat().st_size > max_size_mb * 1024 * 1024:
            return False
        
        # Debounce: Don't process same file too quickly
        last_time = self.last_processed.get(filepath, 0)
        if time.time() - last_time < self.debounce_time:
            return False
        
        return True
    
    def detect_ide(self, filepath: str) -> Optional[str]:
        """Detect which IDE based on path"""
        path_str = str(filepath).lower()
        
        if '.vscode' in path_str or 'vscode' in path_str:
            return 'VS Code'
        elif 'pycharm' in path_str or '.idea' in path_str:
            if 'pycharm' in path_str:
                return 'PyCharm'
            return 'IntelliJ IDEA'
        elif 'eclipse' in path_str:
            return 'Eclipse'
        elif 'netbeans' in path_str:
            return 'NetBeans'
        
        return None
    
    def detect_project_path(self, filepath: str) -> Optional[str]:
        """Try to detect project root"""
        path = Path(filepath)
        
        # Look for common project indicators
        indicators = ['.git', 'package.json', 'pom.xml', 'build.gradle', 
                     'Cargo.toml', 'go.mod', 'requirements.txt', 'setup.py']
        
        current = path.parent
        while current != current.parent:  # Stop at root
            for indicator in indicators:
                if (current / indicator).exists():
                    return str(current)
            current = current.parent
        
        # Fallback: use watched directory
        filepath_str = str(filepath)
        for watched_dir in config.get('watched_directories', []):
            if filepath_str.startswith(watched_dir):
                return watched_dir
        
        return None
    
    def index_file(self, filepath: str):
        """Index a single file"""
        with self.processing_lock:
            if not self.should_process_file(filepath):
                return
            
            self.last_processed[filepath] = time.time()
            
            try:
                # Read file content
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                # Detect metadata
                path = Path(filepath)
                language = self.LANGUAGE_MAP.get(path.suffix, 'Unknown')
                ide = self.detect_ide(filepath)
                project_path = self.detect_project_path(filepath)
                
                # Save to database
                file_id = db.save_code_file(
                    filepath=str(path),
                    content=content,
                    language=language,
                    ide=ide,
                    project_path=project_path
                )
                
                self.indexed_files.add(filepath)
                
                print(f"✅ Indexed: {path.name} ({language})")
                
                # Analyze patterns if AI is enabled
                if ai.enabled and len(content) < 10000:  # Only for smaller files
                    try:
                        analysis = ai.analyze_code_patterns(content, language, filepath)
                        
                        # Save detected patterns
                        if analysis and 'patterns' in analysis:
                            for pattern in analysis['patterns']:
                                if pattern.get('type') == 'design_pattern':
                                    db.save_pattern(
                                        pattern_type='design_pattern',
                                        pattern_name=pattern.get('name', 'Unknown'),
                                        code_snippet=content[:500],
                                        language=language,
                                        project=project_path
                                    )
                    except Exception as e:
                        print(f"⚠️  Pattern analysis failed: {e}")
                
            except Exception as e:
                print(f"❌ Error indexing {filepath}: {e}")
    
    def on_modified(self, event):
        """Handle file modification"""
        if isinstance(event, (FileModifiedEvent, FileCreatedEvent)) and not event.is_directory:
            self.index_file(event.src_path)
    
    def on_created(self, event):
        """Handle file creation"""
        if not event.is_directory:
            self.index_file(event.src_path)

class IndexerManager:
    """Manages file watching and indexing"""
    
    def __init__(self):
        self.observer = Observer()
        self.handler = CodeIndexer()
        self.running = False
    
    def start_watching(self):
        """Start watching configured directories"""
        watched_dirs = config.get('watched_directories', [])
        
        if not watched_dirs:
            print("⚠️  No directories configured for watching.")
            print("   Use 'codemind add <directory>' to add directories.")
            return
        
        for directory in watched_dirs:
            if os.path.exists(directory):
                self.observer.schedule(self.handler, directory, recursive=True)
                print(f"👁️  Watching: {directory}")
            else:
                print(f"⚠️  Directory not found: {directory}")
        
        self.observer.start()
        self.running = True
        print("✅ CodeMind indexer started!")
    
    def initial_index(self):
        """Perform initial indexing of all files"""
        watched_dirs = config.get('watched_directories', [])
        
        if not watched_dirs:
            return
        
        print("🔍 Performing initial indexing...")
        
        total_files = 0
        for directory in watched_dirs:
            if not os.path.exists(directory):
                continue
            
            for root, dirs, files in os.walk(directory):
                # Skip ignored directories
                dirs[:] = [d for d in dirs if d not in config.get('ignored_dirs', [])]
                
                for file in files:
                    filepath = os.path.join(root, file)
                    if self.handler.should_process_file(filepath):
                        self.handler.index_file(filepath)
                        total_files += 1
        
        print(f"✅ Initial indexing complete! Indexed {total_files} files.")
    
    def stop_watching(self):
        """Stop watching"""
        if self.running:
            self.observer.stop()
            self.observer.join()
            self.running = False
            print("🛑 CodeMind indexer stopped")
    
    def reindex_all(self):
        """Re-index all files"""
        print("♻️  Re-indexing all files...")
        self.handler.indexed_files.clear()
        self.handler.last_processed.clear()
        self.initial_index()

# Global indexer instance
indexer = IndexerManager()
