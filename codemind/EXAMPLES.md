# CodeMind - Example Usage Guide

This guide shows practical examples of how to use CodeMind effectively.

---

## 🚀 Getting Started

### 1. Initial Setup
```bash
# Run setup wizard
python codemind.py setup

# Enter your Gemini API key when prompted
# Add your project directories
```

### 2. Add Multiple Directories
```bash
# Add individual directories
python codemind.py add ~/projects/web-app
python codemind.py add ~/projects/data-science
python codemind.py add ~/projects/scripts

# List all watched directories
python codemind.py list
```

### 3. Start Indexing
```bash
# Start indexing and watching for changes
python codemind.py start

# This will:
# - Index all files in watched directories
# - Monitor for file changes in real-time
# - Learn patterns as you code
```

---

## 🔍 Search Examples

### Basic Code Search
```bash
# Search for specific functionality
python codemind.py search "database connection"
python codemind.py search "user authentication"
python codemind.py search "API endpoint"
```

### AI-Powered Questions
```bash
# Ask natural language questions
python codemind.py ask "where is the login implemented?"
python codemind.py ask "how does the payment processing work?"
python codemind.py ask "what libraries am I using for HTTP requests?"
python codemind.py ask "show me all the API routes"
```

---

## 📊 Code Analysis

### Review Your Code
```bash
# Get AI code review
python codemind.py review src/main.py
python codemind.py review backend/api.py
python codemind.py review utils/helpers.js

# CodeMind will analyze:
# - Potential bugs
# - Security vulnerabilities
# - Performance issues
# - Code style improvements
```

### Find Similar Solutions
```bash
# Find similar code across projects
python codemind.py similar src/auth.py

# CodeMind will show:
# - Similar patterns from other projects
# - How you solved this problem before
# - Reusable code snippets
```

### View Learned Patterns
```bash
# See what patterns CodeMind learned from your code
python codemind.py patterns

# Example output:
# • Singleton Pattern (Python) - Used 5 times
# • Factory Pattern (Java) - Used 3 times
# • Error Handling Pattern (JavaScript) - Used 12 times
```

---

## 🔄 Code Conversion

### Convert Between Languages
```bash
# Python to JavaScript
python codemind.py convert script.py to JavaScript

# Java to Python
python codemind.py convert Main.java to Python

# C++ to Rust
python codemind.py convert algorithm.cpp to Rust

# JavaScript to TypeScript
python codemind.py convert app.js to TypeScript
```

---

## 🚀 Git Integration

### Generate Commit Messages
```bash
# Generate AI commit message for staged changes
python codemind.py git message ~/projects/my-app

# Example output:
# "feat: add user authentication with JWT tokens"
```

### Review Changes Before Committing
```bash
# Get AI review of uncommitted changes
python codemind.py git review ~/projects/my-app

# CodeMind will analyze:
# - Quality of changes
# - Potential issues
# - Whether to split into multiple commits
```

### Auto-Commit with AI Message
```bash
# Automatically stage, generate message, and commit
python codemind.py git commit ~/projects/my-app
```

### Check Git Status
```bash
# View detailed git status
python codemind.py git status ~/projects/my-app
```

---

## 🎯 Real-World Scenarios

### Scenario 1: Starting a New Feature
```bash
# Find how you implemented similar features
python codemind.py ask "how did I implement user registration?"
python codemind.py similar src/auth/register.py

# Review what patterns you typically use
python codemind.py patterns

# Now implement the new feature using your learned patterns!
```

### Scenario 2: Debugging
```bash
# Find where a specific function is used
python codemind.py search "processPayment"

# Understand how it works
python codemind.py ask "explain the payment processing flow"

# Review for bugs
python codemind.py review src/payment.py
```

### Scenario 3: Code Refactoring
```bash
# Before refactoring, find all related code
python codemind.py search "legacy database code"

# See what patterns you use now
python codemind.py patterns

# Find better implementations
python codemind.py similar src/old_code.py

# Review your changes before committing
python codemind.py git review ~/projects/my-app
```

### Scenario 4: Learning a Codebase
```bash
# New to a project? Ask questions!
python codemind.py ask "what does this application do?"
python codemind.py ask "where is the main entry point?"
python codemind.py ask "how is the database structured?"
python codemind.py ask "what APIs does this expose?"
```

### Scenario 5: Cross-Project Code Reuse
```bash
# Working on ProjectB, want to use code from ProjectA
python codemind.py ask "I need authentication, what have I used before?"
python codemind.py similar ~/projects/ProjectB/src/auth.py

# CodeMind will find relevant auth implementations from all projects
```

---

## 💡 Pro Tips

### Tip 1: Use Descriptive Queries
❌ Bad: `python codemind.py ask "code"`
✅ Good: `python codemind.py ask "where is the user authentication implemented?"`

### Tip 2: Review Code Regularly
```bash
# Set up a habit of reviewing before commits
python codemind.py review src/newfeature.py
python codemind.py git review ~/projects/my-app
python codemind.py git commit ~/projects/my-app
```

### Tip 3: Learn from Your Patterns
```bash
# Regularly check what patterns you're using
python codemind.py patterns

# This helps you:
# - Identify your coding style
# - Find areas for improvement
# - Maintain consistency
```

### Tip 4: Keep Your Index Fresh
```bash
# If you added new projects, restart indexing
python codemind.py start

# Check statistics to see what's indexed
python codemind.py stats
```

### Tip 5: Use for Code Reviews
```bash
# Before submitting PR, get AI review
python codemind.py review src/feature.py

# Review git changes
python codemind.py git review ~/projects/my-app

# Generate good commit messages
python codemind.py git message ~/projects/my-app
```

---

## 📈 Workflow Integration

### Daily Coding Workflow
```bash
# Morning: Start CodeMind
python codemind.py start

# While coding: Ask questions
python codemind.py ask "how did I handle errors in previous projects?"

# Before committing: Review
python codemind.py review src/newcode.py
python codemind.py git review ~/projects/my-app

# Commit with AI message
python codemind.py git commit ~/projects/my-app
```

### Weekly Review
```bash
# Check learned patterns
python codemind.py patterns

# Review statistics
python codemind.py stats

# Search for technical debt
python codemind.py search "TODO"
python codemind.py search "FIXME"
```

---

## 🎓 Advanced Usage

### Custom Queries
```bash
# Complex architectural questions
python codemind.py ask "how does data flow from API to database?"
python codemind.py ask "what security measures are implemented?"
python codemind.py ask "where are environment variables used?"
```

### Cross-Language Development
```bash
# Convert implementations between languages
python codemind.py convert backend.py to JavaScript
python codemind.py convert frontend.js to TypeScript
```

### Pattern Analysis
```bash
# Find specific patterns
python codemind.py search "Singleton"
python codemind.py search "Factory"
python codemind.py search "Observer"

# Ask about patterns
python codemind.py ask "where am I using the Factory pattern?"
```

---

## 🐛 Troubleshooting

### CodeMind Not Finding Results
```bash
# Check if files are indexed
python codemind.py stats

# Re-index if needed
python codemind.py start
```

### AI Features Not Working
```bash
# Reconfigure API key
python codemind.py setup
# Re-enter your Gemini API key
```

### Slow Performance
```bash
# Check statistics
python codemind.py stats

# If too many files, consider:
# 1. Removing unnecessary directories
# 2. Adding directories to ignored_dirs in config
```

---

## 🎉 Success Stories

### Example 1: Saved 2 Hours
"Needed to implement OAuth. CodeMind found my OAuth implementation from 3 projects ago in seconds!"

### Example 2: Caught Security Bug
"Code review caught a SQL injection vulnerability I missed. Saved me from a major security issue."

### Example 3: Consistent Code Style
"CodeMind learned my patterns and helps me maintain consistent code style across all projects."

---

## 📚 Learn More

- Full documentation: README.md
- All commands: `python codemind.py help`
- Configuration: `~/.codemind/config.json`

---

**Happy Coding! 🚀**
