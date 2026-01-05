# CodeMind - Project Structure & Architecture

## 📁 File Structure

```
codemind/
│
├── codemind.py              # Main entry point
├── cli.py                   # Command-line interface
├── config.py                # Configuration management
├── database.py              # Database operations
├── ai_engine.py             # AI/ML features
├── indexer.py               # File monitoring & indexing
├── git_integration.py       # Git repository operations
├── test.py                  # Test suite
├── install.sh               # Installation script
│
├── requirements.txt         # Python dependencies
├── .gitignore              # Git ignore rules
├── LICENSE                 # MIT License
│
├── README.md               # Main documentation
├── EXAMPLES.md             # Usage examples
├── PORTFOLIO.md            # Resume/portfolio guide
└── PROJECT_STRUCTURE.md    # This file
```

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                    User (CLI)                           │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                   CLI Interface                          │
│  • Command parsing                                       │
│  • User interaction                                      │
│  • Output formatting                                     │
└─────────────────────────────────────────────────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
        ▼                 ▼                 ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   Indexer    │  │  AI Engine   │  │ Git Assistant│
│              │  │              │  │              │
│ • File watch │  │ • Semantic   │  │ • Commit msg │
│ • Code parse │  │   search     │  │ • PR review  │
│ • Pattern    │  │ • Code review│  │ • Diff       │
│   detect     │  │ • Convert    │  │   analysis   │
└──────────────┘  └──────────────┘  └──────────────┘
        │                 │                 │
        └─────────────────┼─────────────────┘
                          ▼
                  ┌──────────────┐
                  │   Database   │
                  │              │
                  │ • SQLite     │
                  │ • 7 Tables   │
                  │ • Indexes    │
                  └──────────────┘
                          │
                          ▼
                  ┌──────────────┐
                  │ File System  │
                  │ & Git Repos  │
                  └──────────────┘
```

---

## 📦 Module Breakdown

### 1. **config.py** - Configuration Manager
**Purpose:** Centralized configuration and settings management

**Key Components:**
- `Config` class: Main configuration handler
- `config` instance: Global singleton

**Responsibilities:**
- Load/save configuration from JSON
- Manage API keys securely
- Handle watched directories
- Store user preferences

**Data Storage:**
- Location: `~/.codemind/config.json`
- Format: JSON

**Key Methods:**
```python
config.get(key, default)        # Get config value
config.set(key, value)          # Set config value
config.add_watched_directory()  # Add directory
config.get_api_key()           # Get API key
```

---

### 2. **database.py** - Database Manager
**Purpose:** All data persistence and retrieval operations

**Key Components:**
- `DatabaseManager` class: Main DB handler
- `db` instance: Global database connection

**Database Schema:**

```sql
code_files           # Main file index
├── id (PK)
├── filepath (unique)
├── filename
├── language
├── ide
├── project_path
├── file_hash
├── size_bytes
├── line_count
└── timestamps

code_content         # Version history
├── id (PK)
├── file_id (FK)
├── content
├── version
└── created_at

code_patterns        # Learned patterns
├── id (PK)
├── pattern_type
├── pattern_name
├── code_snippet
├── language
├── frequency
└── projects

git_commits          # Git history
├── id (PK)
├── repo_path
├── commit_hash
├── commit_message
├── ai_generated_message
├── files_changed
└── timestamps

knowledge_base       # Saved knowledge
├── id (PK)
├── source
├── title
├── content
├── url
└── tags

code_relationships   # File dependencies
├── id (PK)
├── from_file_id (FK)
├── to_file_id (FK)
├── relationship_type
└── details

search_index         # Optimized search
├── id (PK)
├── file_id (FK)
├── index_type
└── searchable_text
```

**Key Features:**
- Thread-safe operations
- Write-Ahead Logging (WAL)
- Automatic indexing
- Version history
- Efficient queries

**Key Methods:**
```python
db.save_code_file()      # Save/update file
db.get_file_content()    # Get latest content
db.search_code()         # Search through code
db.save_pattern()        # Save learned pattern
db.get_patterns()        # Get patterns
db.save_knowledge()      # Save knowledge
db.get_stats()           # Get statistics
```

---

### 3. **ai_engine.py** - AI Integration
**Purpose:** All AI-powered features using Gemini API

**Key Components:**
- `AIEngine` class: Main AI handler
- `ai` instance: Global AI engine

**Features Implemented:**

1. **Semantic Search**
   - Natural language code search
   - Context understanding
   - Relevance ranking

2. **Code Analysis**
   - Pattern detection
   - Anti-pattern identification
   - Suggestion generation

3. **Code Review**
   - Bug detection
   - Security analysis
   - Performance issues
   - Style checking

4. **Cross-Project Learning**
   - Similar solution finding
   - Pattern matching
   - Code reuse suggestions

5. **Git Integration**
   - Commit message generation
   - Change review
   - Commit splitting

6. **Code Conversion**
   - Language translation
   - Logic preservation
   - Comment generation

7. **General Chat**
   - Code explanations
   - Technical Q&A
   - Documentation help

**Key Methods:**
```python
ai.semantic_search()           # Smart search
ai.analyze_code_patterns()     # Pattern detection
ai.find_similar_solutions()    # Cross-project
ai.review_code()               # Code review
ai.generate_commit_message()   # Git helper
ai.convert_code()              # Language conversion
ai.chat()                      # General Q&A
```

**API Usage:**
- Model: Gemini 1.5 Flash
- Token management
- Error handling
- Response parsing

---

### 4. **indexer.py** - File Monitoring
**Purpose:** Watch directories and index code files

**Key Components:**
- `CodeIndexer` class: File event handler
- `IndexerManager` class: Orchestrator
- `indexer` instance: Global manager

**Features:**

1. **File Watching**
   - Real-time monitoring
   - Recursive directory scanning
   - Debouncing (prevent duplicates)

2. **Language Detection**
   - 15+ languages supported
   - Extension-based detection
   - Configurable mappings

3. **IDE Detection**
   - VS Code
   - PyCharm
   - IntelliJ IDEA
   - Eclipse, NetBeans

4. **Project Detection**
   - Git repository detection
   - Project root finding
   - Workspace identification

5. **Smart Filtering**
   - Ignore patterns
   - File size limits
   - Extension filters

**Key Methods:**
```python
indexer.start_watching()    # Start monitoring
indexer.initial_index()     # Index all files
indexer.stop_watching()     # Stop monitoring
indexer.reindex_all()       # Re-index everything
```

**File Processing:**
```
File Change Event
       ↓
   Debounce (2s)
       ↓
  Should Process?
       ↓
  Read File Content
       ↓
  Detect Language/IDE
       ↓
   Save to DB
       ↓
  AI Pattern Analysis
```

---

### 5. **git_integration.py** - Git Operations
**Purpose:** Git repository monitoring and assistance

**Key Components:**
- `GitAssistant` class: Git handler
- `git_assistant` instance: Global assistant

**Features:**

1. **Status Tracking**
   - Modified files
   - New files
   - Deleted files

2. **Diff Analysis**
   - Staged changes
   - Unstaged changes
   - Full diff retrieval

3. **Commit Assistance**
   - AI message generation
   - Auto-commit
   - Commit history

4. **Change Review**
   - Pre-commit review
   - Quality assessment
   - Split suggestions

5. **Remote Comparison**
   - Ahead/behind tracking
   - Sync status

**Key Methods:**
```python
git_assistant.get_git_status()           # Status
git_assistant.get_git_diff()             # Diff
git_assistant.generate_commit_message()  # AI msg
git_assistant.review_changes()           # Review
git_assistant.auto_commit()              # Commit
```

---

### 6. **cli.py** - Command Line Interface
**Purpose:** User interaction and command processing

**Key Components:**
- `CLI` class: Command handler
- Command routing
- Help system

**Available Commands:**

```
Setup Commands:
  setup              Initial configuration
  add <dir>          Add watched directory
  remove <dir>       Remove directory
  list               List directories

Indexing Commands:
  start              Start watching/indexing

Search Commands:
  search <query>     Search code
  ask <question>     Ask AI

Analysis Commands:
  review <file>      Code review
  patterns           Show patterns
  similar <file>     Find similar code
  convert <file>     Convert language

Git Commands:
  git status         Git status
  git message        Generate message
  git review         Review changes
  git commit         Auto-commit

Other Commands:
  stats              Show statistics
  help               Show help
```

**Command Flow:**
```
User Input
    ↓
Parse Command
    ↓
Validate Args
    ↓
Execute Function
    ↓
Format Output
    ↓
Display to User
```

---

## 🔄 Data Flow Examples

### Example 1: File Change Detection
```
1. User saves file in IDE
2. OS generates file system event
3. Watchdog detects event
4. CodeIndexer.on_modified() triggered
5. Debounce check (prevent duplicates)
6. File content read
7. Language/IDE detected
8. Database.save_code_file() called
9. File hash checked for changes
10. Content saved to DB
11. AI pattern analysis (optional)
12. Pattern saved to DB
```

### Example 2: Semantic Search
```
1. User: codemind ask "where is authentication?"
2. CLI parses command
3. Database.get_all_files() - get context
4. AIEngine.semantic_search() called
5. Build prompt with file context
6. Send to Gemini API
7. Parse AI response
8. Extract relevant files
9. Format results
10. Display to user
```

### Example 3: Code Review
```
1. User: codemind review src/main.py
2. CLI reads file content
3. Detect language from extension
4. AIEngine.review_code() called
5. Build review prompt
6. Send to Gemini API
7. Parse JSON response
8. Extract bugs/security/performance
9. Format review results
10. Display with severity levels
```

---

## 🔐 Security Considerations

1. **API Key Storage**
   - Stored in config file: `~/.codemind/config.json`
   - Not in git repository
   - File permissions: 600 (user only)

2. **Database Security**
   - Local SQLite database
   - No network exposure
   - User-specific storage

3. **Code Privacy**
   - All processing local
   - Only analysis sent to AI
   - No telemetry/tracking

---

## ⚡ Performance Optimizations

1. **Database**
   - WAL mode for concurrent access
   - Strategic indexes on frequent queries
   - Connection pooling
   - Prepared statements

2. **File Watching**
   - Debouncing (2s delay)
   - File size limits
   - Smart filtering
   - Ignore patterns

3. **AI Calls**
   - Token limit management
   - Caching (planned)
   - Batch processing
   - Error retry logic

4. **Memory**
   - Streaming large files
   - Lazy loading
   - Resource cleanup
   - Thread management

---

## 🧪 Testing Strategy

**Test Levels:**

1. **Unit Tests** (test.py)
   - Module imports
   - Configuration
   - Database operations
   - AI engine
   - CLI commands

2. **Integration Tests** (planned)
   - End-to-end workflows
   - Multi-module interactions
   - Error scenarios

3. **Performance Tests** (planned)
   - Indexing speed
   - Query performance
   - Memory usage

---

## 🚀 Deployment

**Installation:**
```bash
./install.sh
```

**Manual Setup:**
```bash
pip install -r requirements.txt
python codemind.py setup
```

**System Service** (optional):
```bash
# Can be run as systemd service
# For continuous monitoring
```

---

## 📈 Future Architecture Improvements

1. **Web Interface**
   - Flask/FastAPI backend
   - React frontend
   - Real-time updates (WebSocket)

2. **Microservices**
   - Separate indexer service
   - Separate AI service
   - API gateway

3. **Distributed**
   - Multiple machines
   - Shared database
   - Load balancing

4. **Cloud Integration**
   - Optional cloud sync
   - Team collaboration
   - Remote indexing

---

## 🎯 Design Decisions & Rationale

### Why SQLite?
- ✅ Zero configuration
- ✅ Single file database
- ✅ Fast for local use
- ✅ Good enough for 100k+ files
- ❌ Not for multi-user (yet)

### Why Threading (not asyncio)?
- ✅ Simpler to understand
- ✅ Works well with Watchdog
- ✅ SQLite handles it well
- ✅ Good for I/O-bound tasks

### Why Gemini (not GPT)?
- ✅ Free tier available
- ✅ Good code understanding
- ✅ Fast response times
- ✅ Generous token limits

### Why CLI (not GUI)?
- ✅ Developer-friendly
- ✅ Automation-ready
- ✅ Terminal integration
- ✅ Faster development
- 🔄 GUI can be added later

---

## 📚 Code Quality Standards

1. **Documentation**
   - Docstrings for all functions
   - Inline comments for complex logic
   - Type hints (planned)

2. **Error Handling**
   - Try-catch blocks
   - Graceful degradation
   - User-friendly errors

3. **Code Style**
   - PEP 8 compliant
   - Consistent naming
   - Modular design

4. **Testing**
   - Unit tests for core logic
   - Integration tests
   - Manual testing checklist

---

This architecture is designed to be:
- **Modular**: Easy to extend
- **Scalable**: Can handle large codebases
- **Maintainable**: Clear separation of concerns
- **Testable**: Isolated components
- **Production-ready**: Error handling, logging, optimization
