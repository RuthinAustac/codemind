"""
Database management for CodeMind
Handles all data storage and retrieval operations
"""
import sqlite3
import threading
import time
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Tuple
from config import config

class DatabaseManager:
    """Centralized database management with thread safety"""
    
    def __init__(self):
        self.db_path = config.db_path
        self.lock = threading.Lock()
        self._init_database()
    
    def _get_connection(self):
        """Get a thread-safe database connection"""
        conn = sqlite3.connect(str(self.db_path), check_same_thread=False, timeout=30)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        return conn
    
    def _init_database(self):
        """Initialize all database tables"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Code files table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS code_files (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filepath TEXT UNIQUE NOT NULL,
                    filename TEXT NOT NULL,
                    language TEXT NOT NULL,
                    ide TEXT,
                    project_path TEXT,
                    file_hash TEXT NOT NULL,
                    size_bytes INTEGER,
                    line_count INTEGER,
                    last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    indexed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Code content table (stores actual code)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS code_content (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_id INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    version INTEGER DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (file_id) REFERENCES code_files(id) ON DELETE CASCADE
                )
            """)
            
            # Code patterns table (for learning user's coding style)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS code_patterns (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pattern_type TEXT NOT NULL,
                    pattern_name TEXT NOT NULL,
                    code_snippet TEXT NOT NULL,
                    language TEXT NOT NULL,
                    frequency INTEGER DEFAULT 1,
                    projects TEXT,
                    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Git commits table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS git_commits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    repo_path TEXT NOT NULL,
                    commit_hash TEXT,
                    commit_message TEXT,
                    ai_generated_message TEXT,
                    files_changed TEXT,
                    lines_added INTEGER,
                    lines_removed INTEGER,
                    committed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Knowledge base table (Stack Overflow, docs, etc.)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS knowledge_base (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT NOT NULL,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    url TEXT,
                    language TEXT,
                    tags TEXT,
                    usefulness_score INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Code relationships table (function calls, imports, etc.)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS code_relationships (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    from_file_id INTEGER NOT NULL,
                    to_file_id INTEGER NOT NULL,
                    relationship_type TEXT NOT NULL,
                    details TEXT,
                    FOREIGN KEY (from_file_id) REFERENCES code_files(id) ON DELETE CASCADE,
                    FOREIGN KEY (to_file_id) REFERENCES code_files(id) ON DELETE CASCADE
                )
            """)
            
            # Search index table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS search_index (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_id INTEGER NOT NULL,
                    index_type TEXT NOT NULL,
                    searchable_text TEXT NOT NULL,
                    metadata TEXT,
                    FOREIGN KEY (file_id) REFERENCES code_files(id) ON DELETE CASCADE
                )
            """)
            
            # Create indexes for performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_filepath ON code_files(filepath)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_language ON code_files(language)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_file_hash ON code_files(file_hash)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_search_text ON search_index(searchable_text)")
            
            conn.commit()
            conn.close()
            print("✅ Database initialized successfully")
    
    def save_code_file(self, filepath: str, content: str, language: str, 
                       ide: str = None, project_path: str = None) -> int:
        """Save or update a code file"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            filepath = str(Path(filepath).resolve())
            filename = Path(filepath).name
            file_hash = hashlib.md5(content.encode()).hexdigest()
            size_bytes = len(content.encode())
            line_count = content.count('\n') + 1
            
            # Check if file exists
            cursor.execute("SELECT id, file_hash FROM code_files WHERE filepath = ?", (filepath,))
            existing = cursor.fetchone()
            
            if existing:
                file_id = existing['id']
                old_hash = existing['file_hash']
                
                # Only update if content changed
                if old_hash != file_hash:
                    cursor.execute("""
                        UPDATE code_files 
                        SET file_hash = ?, size_bytes = ?, line_count = ?, 
                            language = ?, ide = ?, last_modified = CURRENT_TIMESTAMP
                        WHERE id = ?
                    """, (file_hash, size_bytes, line_count, language, ide, file_id))
                    
                    # Save new version of content
                    cursor.execute("""
                        INSERT INTO code_content (file_id, content)
                        VALUES (?, ?)
                    """, (file_id, content))
            else:
                # Insert new file
                cursor.execute("""
                    INSERT INTO code_files 
                    (filepath, filename, language, ide, project_path, file_hash, size_bytes, line_count)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (filepath, filename, language, ide, project_path, file_hash, size_bytes, line_count))
                
                file_id = cursor.lastrowid
                
                # Save content
                cursor.execute("""
                    INSERT INTO code_content (file_id, content)
                    VALUES (?, ?)
                """, (file_id, content))
            
            conn.commit()
            conn.close()
            return file_id
    
    def get_file_content(self, filepath: str) -> Optional[str]:
        """Get the latest content of a file"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            filepath = str(Path(filepath).resolve())
            
            cursor.execute("""
                SELECT cc.content 
                FROM code_files cf
                JOIN code_content cc ON cf.id = cc.file_id
                WHERE cf.filepath = ?
                ORDER BY cc.created_at DESC
                LIMIT 1
            """, (filepath,))
            
            result = cursor.fetchone()
            conn.close()
            
            return result['content'] if result else None
    
    def search_code(self, query: str, language: str = None) -> List[Dict]:
        """Search through all indexed code"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            sql = """
                SELECT DISTINCT cf.filepath, cf.filename, cf.language, 
                       cc.content, cf.project_path
                FROM code_files cf
                JOIN code_content cc ON cf.id = cc.file_id
                WHERE cc.content LIKE ?
            """
            params = [f"%{query}%"]
            
            if language:
                sql += " AND cf.language = ?"
                params.append(language)
            
            sql += " ORDER BY cf.last_modified DESC LIMIT 50"
            
            cursor.execute(sql, params)
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            return results
    
    def get_all_files(self, language: str = None, project_path: str = None) -> List[Dict]:
        """Get all indexed files"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            sql = "SELECT * FROM code_files WHERE 1=1"
            params = []
            
            if language:
                sql += " AND language = ?"
                params.append(language)
            
            if project_path:
                sql += " AND project_path = ?"
                params.append(project_path)
            
            sql += " ORDER BY last_modified DESC"
            
            cursor.execute(sql, params)
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            return results
    
    def save_pattern(self, pattern_type: str, pattern_name: str, 
                    code_snippet: str, language: str, project: str = None):
        """Save a detected code pattern"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Check if pattern exists
            cursor.execute("""
                SELECT id, frequency, projects FROM code_patterns
                WHERE pattern_name = ? AND language = ?
            """, (pattern_name, language))
            
            existing = cursor.fetchone()
            
            if existing:
                # Update frequency and projects
                freq = existing['frequency'] + 1
                projects = existing['projects'] or ""
                if project and project not in projects:
                    projects = f"{projects},{project}" if projects else project
                
                cursor.execute("""
                    UPDATE code_patterns
                    SET frequency = ?, projects = ?, last_seen = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (freq, projects, existing['id']))
            else:
                # Insert new pattern
                cursor.execute("""
                    INSERT INTO code_patterns 
                    (pattern_type, pattern_name, code_snippet, language, projects)
                    VALUES (?, ?, ?, ?, ?)
                """, (pattern_type, pattern_name, code_snippet, language, project))
            
            conn.commit()
            conn.close()
    
    def get_patterns(self, language: str = None, min_frequency: int = 2) -> List[Dict]:
        """Get learned code patterns"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            sql = "SELECT * FROM code_patterns WHERE frequency >= ?"
            params = [min_frequency]
            
            if language:
                sql += " AND language = ?"
                params.append(language)
            
            sql += " ORDER BY frequency DESC"
            
            cursor.execute(sql, params)
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            return results
    
    def save_knowledge(self, source: str, title: str, content: str, 
                      url: str = None, language: str = None, tags: str = None):
        """Save knowledge base entry"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO knowledge_base (source, title, content, url, language, tags)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (source, title, content, url, language, tags))
            
            conn.commit()
            conn.close()
    
    def search_knowledge(self, query: str) -> List[Dict]:
        """Search knowledge base"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM knowledge_base
                WHERE title LIKE ? OR content LIKE ? OR tags LIKE ?
                ORDER BY usefulness_score DESC, created_at DESC
                LIMIT 20
            """, (f"%{query}%", f"%{query}%", f"%{query}%"))
            
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            return results
    
    def save_git_commit(self, repo_path: str, files_changed: List[str],
                       lines_added: int = 0, lines_removed: int = 0,
                       commit_hash: str = None, commit_message: str = None,
                       ai_message: str = None):
        """Save git commit information"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            files_str = ",".join(files_changed)
            
            cursor.execute("""
                INSERT INTO git_commits 
                (repo_path, commit_hash, commit_message, ai_generated_message, 
                 files_changed, lines_added, lines_removed)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (repo_path, commit_hash, commit_message, ai_message, 
                  files_str, lines_added, lines_removed))
            
            conn.commit()
            conn.close()
    
    def get_stats(self) -> Dict:
        """Get database statistics"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            stats = {}
            
            cursor.execute("SELECT COUNT(*) as count FROM code_files")
            stats['total_files'] = cursor.fetchone()['count']
            
            cursor.execute("SELECT COUNT(DISTINCT language) as count FROM code_files")
            stats['languages'] = cursor.fetchone()['count']
            
            cursor.execute("SELECT COUNT(*) as count FROM code_patterns WHERE frequency >= 2")
            stats['learned_patterns'] = cursor.fetchone()['count']
            
            cursor.execute("SELECT COUNT(*) as count FROM knowledge_base")
            stats['knowledge_entries'] = cursor.fetchone()['count']
            
            cursor.execute("SELECT SUM(size_bytes) as total FROM code_files")
            stats['total_size_bytes'] = cursor.fetchone()['total'] or 0
            
            cursor.execute("SELECT SUM(line_count) as total FROM code_files")
            stats['total_lines'] = cursor.fetchone()['total'] or 0
            
            conn.close()
            return stats

# Global database instance
db = DatabaseManager()
