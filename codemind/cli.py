"""
CLI Interface for CodeMind
Command-line interface for all features
"""
import sys
import os
from pathlib import Path
from config import config
from database import db
from ai_engine import ai
from indexer import indexer
from git_integration import git_assistant

class CLI:
    """Command-line interface"""
    
    def __init__(self):
        self.commands = {
            'setup': self.setup,
            'add': self.add_directory,
            'remove': self.remove_directory,
            'list': self.list_directories,
            'start': self.start_indexing,
            'search': self.search_code,
            'ask': self.ask_question,
            'review': self.review_code,
            'patterns': self.show_patterns,
            'similar': self.find_similar,
            'convert': self.convert_code,
            'git': self.git_commands,
            'stats': self.show_stats,
            'help': self.show_help,
        }
    
    def run(self, args):
        """Run CLI command"""
        if not args or args[0] not in self.commands:
            self.show_help()
            return
        
        command = args[0]
        self.commands[command](args[1:])
    
    def setup(self, args):
        """Initial setup"""
        print("🚀 CodeMind Setup")
        print("-" * 50)
        
        # Check for API key
        current_key = config.get_api_key()
        if current_key:
            print(f"✅ API Key: Configured ({current_key[:10]}...)")
            change = input("   Change API key? (y/n): ").lower()
            if change != 'y':
                current_key = None
        
        if not current_key:
            print("\n📝 Gemini API Key")
            print("   Get your free API key from: https://makersuite.google.com/app/apikey")
            api_key = input("   Enter API key: ").strip()
            
            if api_key:
                config.set_api_key(api_key)
                print("   ✅ API key saved!")
            else:
                print("   ⚠️  No API key provided. AI features will be disabled.")
        
        # Add directories
        print("\n📁 Add Directories to Watch")
        print("   Add directories containing your code projects")
        
        while True:
            directory = input("   Directory path (or Enter to skip): ").strip()
            if not directory:
                break
            
            if os.path.exists(directory):
                config.add_watched_directory(directory)
                print(f"   ✅ Added: {directory}")
            else:
                print(f"   ❌ Directory not found: {directory}")
        
        # Add git repos
        print("\n🔧 Add Git Repositories (for commit assistance)")
        
        while True:
            repo = input("   Git repo path (or Enter to skip): ").strip()
            if not repo:
                break
            
            if os.path.exists(repo) and (Path(repo) / '.git').exists():
                config.add_git_repo(repo)
                print(f"   ✅ Added: {repo}")
            else:
                print(f"   ❌ Not a git repository: {repo}")
        
        print("\n✅ Setup complete!")
        print("   Run 'codemind start' to begin indexing your code")
    
    def add_directory(self, args):
        """Add directory to watch"""
        if not args:
            print("Usage: codemind add <directory>")
            return
        
        directory = args[0]
        if os.path.exists(directory):
            if config.add_watched_directory(directory):
                print(f"✅ Added directory: {directory}")
            else:
                print(f"⚠️  Directory already added: {directory}")
        else:
            print(f"❌ Directory not found: {directory}")
    
    def remove_directory(self, args):
        """Remove directory from watching"""
        if not args:
            print("Usage: codemind remove <directory>")
            return
        
        directory = args[0]
        watched = config.get('watched_directories', [])
        
        if directory in watched:
            watched.remove(directory)
            config.set('watched_directories', watched)
            print(f"✅ Removed directory: {directory}")
        else:
            print(f"⚠️  Directory not in watch list: {directory}")
    
    def list_directories(self, args):
        """List watched directories"""
        watched = config.get('watched_directories', [])
        
        if not watched:
            print("No directories configured.")
            print("Use 'codemind add <directory>' to add directories")
            return
        
        print("📁 Watched Directories:")
        for i, directory in enumerate(watched, 1):
            exists = "✓" if os.path.exists(directory) else "✗"
            print(f"  {i}. [{exists}] {directory}")
    
    def start_indexing(self, args):
        """Start watching and indexing"""
        print("🚀 Starting CodeMind...")
        
        # Perform initial indexing
        indexer.initial_index()
        
        # Start watching
        indexer.start_watching()
        
        print("\n✅ CodeMind is running!")
        print("   - File changes are being monitored")
        print("   - Code is being indexed automatically")
        print("   - Press Ctrl+C to stop")
        
        try:
            import time
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\n🛑 Stopping CodeMind...")
            indexer.stop_watching()
            print("✅ CodeMind stopped")
    
    def search_code(self, args):
        """Search through indexed code"""
        if not args:
            print("Usage: codemind search <query>")
            return
        
        query = ' '.join(args)
        print(f"🔍 Searching for: {query}")
        
        # Basic database search
        results = db.search_code(query)
        
        if not results:
            print("❌ No results found")
            return
        
        print(f"\n📝 Found {len(results)} results:\n")
        
        for i, result in enumerate(results[:10], 1):
            print(f"{i}. {result['filepath']}")
            print(f"   Language: {result['language']}")
            
            # Show context
            content = result['content']
            lines = content.split('\n')
            for j, line in enumerate(lines):
                if query.lower() in line.lower():
                    start = max(0, j - 2)
                    end = min(len(lines), j + 3)
                    print(f"   Lines {start+1}-{end}:")
                    for k in range(start, end):
                        prefix = ">>>" if k == j else "   "
                        print(f"   {prefix} {lines[k][:80]}")
                    break
            print()
        
        # AI semantic search if enabled
        if ai.enabled and len(results) > 0:
            print("\n🤖 AI Analysis:")
            semantic_result = ai.semantic_search(query, results)
            
            print(f"\n{semantic_result['answer']}")
            
            if semantic_result.get('relevant_files'):
                print(f"\n📂 Most Relevant Files:")
                for filepath in semantic_result['relevant_files'][:5]:
                    print(f"  • {filepath}")
    
    def ask_question(self, args):
        """Ask AI about your codebase"""
        if not ai.enabled:
            print("❌ AI features disabled. Configure API key with 'codemind setup'")
            return
        
        if not args:
            print("Usage: codemind ask <question>")
            return
        
        question = ' '.join(args)
        print(f"🤔 Question: {question}\n")
        
        # Get relevant context
        all_files = db.get_all_files()
        
        if not all_files:
            print("⚠️  No code indexed yet. Run 'codemind start' first.")
            return
        
        # Perform semantic search
        results = ai.semantic_search(question, all_files)
        
        print(f"🤖 Answer:\n{results['answer']}\n")
        
        if results.get('explanation'):
            print(f"📖 Explanation:\n{results['explanation']}\n")
        
        if results.get('relevant_files'):
            print(f"📂 Relevant Files:")
            for filepath in results['relevant_files']:
                print(f"  • {filepath}")
    
    def review_code(self, args):
        """Review a code file"""
        if not ai.enabled:
            print("❌ AI features disabled. Configure API key with 'codemind setup'")
            return
        
        if not args:
            print("Usage: codemind review <filepath>")
            return
        
        filepath = args[0]
        
        if not os.path.exists(filepath):
            print(f"❌ File not found: {filepath}")
            return
        
        print(f"🔍 Reviewing: {filepath}\n")
        
        # Read file
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                code = f.read()
        except Exception as e:
            print(f"❌ Error reading file: {e}")
            return
        
        # Detect language
        ext = Path(filepath).suffix
        language = indexer.handler.LANGUAGE_MAP.get(ext, 'Unknown')
        
        # Perform review
        review = ai.review_code(code, language)
        
        print(f"📊 Overall Score: {review.get('overall_score', 0)}/100\n")
        print(f"📝 Summary: {review.get('summary', 'N/A')}\n")
        
        if review.get('bugs'):
            print("🐛 Potential Bugs:")
            for bug in review['bugs']:
                severity = bug.get('severity', 'unknown').upper()
                print(f"  [{severity}] {bug.get('issue', 'N/A')}")
                if bug.get('fix'):
                    print(f"      Fix: {bug['fix']}")
            print()
        
        if review.get('security'):
            print("🔒 Security Issues:")
            for issue in review['security']:
                print(f"  • {issue.get('issue', 'N/A')}")
            print()
        
        if review.get('performance'):
            print("⚡ Performance:")
            for perf in review['performance']:
                print(f"  • {perf.get('issue', 'N/A')}")
            print()
    
    def show_patterns(self, args):
        """Show learned patterns"""
        patterns = db.get_patterns()
        
        if not patterns:
            print("No patterns learned yet.")
            print("CodeMind learns patterns as you code!")
            return
        
        print(f"🎨 Learned Code Patterns ({len(patterns)}):\n")
        
        for pattern in patterns[:20]:
            print(f"• {pattern['pattern_name']} ({pattern['language']})")
            print(f"  Type: {pattern['pattern_type']}")
            print(f"  Used {pattern['frequency']} times")
            if pattern['projects']:
                projects = pattern['projects'].split(',')
                print(f"  Projects: {', '.join(projects[:3])}")
            print()
    
    def find_similar(self, args):
        """Find similar code in other projects"""
        if not ai.enabled:
            print("❌ AI features disabled")
            return
        
        if not args:
            print("Usage: codemind similar <filepath>")
            return
        
        filepath = args[0]
        
        if not os.path.exists(filepath):
            print(f"❌ File not found: {filepath}")
            return
        
        print(f"🔍 Finding similar code to: {filepath}\n")
        
        # Read current file
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                code = f.read()
        except Exception as e:
            print(f"❌ Error reading file: {e}")
            return
        
        ext = Path(filepath).suffix
        language = indexer.handler.LANGUAGE_MAP.get(ext, 'Unknown')
        
        # Get all files
        all_files = db.get_all_files(language=language)
        
        # Find similar
        results = ai.find_similar_solutions(code, language, all_files)
        
        if results:
            for result in results:
                if result.get('similar_patterns'):
                    print("🎯 Similar Patterns Found:")
                    for pattern in result['similar_patterns']:
                        print(f"  • {pattern}")
                    print()
                
                if result.get('suggestions'):
                    print("💡 Suggestions:")
                    for suggestion in result['suggestions']:
                        print(f"  • {suggestion}")
                    print()
                
                if result.get('reference_files'):
                    print("📂 Reference Files:")
                    for ref_file in result['reference_files']:
                        print(f"  • {ref_file}")
        else:
            print("No similar code found")
    
    def convert_code(self, args):
        """Convert code between languages"""
        if not ai.enabled:
            print("❌ AI features disabled")
            return
        
        if len(args) < 3 or args[1].lower() != 'to':
            print("Usage: codemind convert <filepath> to <language>")
            return
        
        filepath = args[0]
        target_lang = args[2]
        
        if not os.path.exists(filepath):
            print(f"❌ File not found: {filepath}")
            return
        
        # Read file
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                code = f.read()
        except Exception as e:
            print(f"❌ Error reading file: {e}")
            return
        
        ext = Path(filepath).suffix
        source_lang = indexer.handler.LANGUAGE_MAP.get(ext, 'Unknown')
        
        print(f"🔄 Converting {source_lang} to {target_lang}...\n")
        
        converted = ai.convert_code(code, source_lang, target_lang)
        
        print("=" * 60)
        print(converted)
        print("=" * 60)
        
        # Offer to save
        save = input("\nSave converted code? (y/n): ").lower()
        if save == 'y':
            output_file = input("Output filename: ").strip()
            if output_file:
                try:
                    with open(output_file, 'w', encoding='utf-8') as f:
                        f.write(converted)
                    print(f"✅ Saved to: {output_file}")
                except Exception as e:
                    print(f"❌ Error saving: {e}")
    
    def git_commands(self, args):
        """Git-related commands"""
        if not args:
            print("Git commands:")
            print("  codemind git status <repo>     - Show git status")
            print("  codemind git message <repo>    - Generate commit message")
            print("  codemind git review <repo>     - Review changes")
            print("  codemind git commit <repo>     - Auto-commit with AI message")
            return
        
        subcommand = args[0]
        
        if subcommand == 'status' and len(args) > 1:
            repo = args[1]
            modified, new, deleted = git_assistant.get_git_status(repo)
            
            print(f"📊 Git Status: {repo}\n")
            if modified:
                print(f"Modified ({len(modified)}):")
                for f in modified[:10]:
                    print(f"  M {f}")
            if new:
                print(f"\nNew ({len(new)}):")
                for f in new[:10]:
                    print(f"  + {f}")
            if deleted:
                print(f"\nDeleted ({len(deleted)}):")
                for f in deleted[:10]:
                    print(f"  - {f}")
        
        elif subcommand == 'message' and len(args) > 1:
            if not ai.enabled:
                print("❌ AI features disabled")
                return
            
            repo = args[1]
            print("🤖 Generating commit message...\n")
            
            message = git_assistant.generate_commit_message(repo)
            if message:
                print(f"Suggested commit message:\n")
                print(f"  {message}")
            else:
                print("No staged changes found")
        
        elif subcommand == 'review' and len(args) > 1:
            if not ai.enabled:
                print("❌ AI features disabled")
                return
            
            repo = args[1]
            print("🔍 Reviewing changes...\n")
            
            review = git_assistant.review_changes(repo)
            if 'review' in review:
                print(review['review'])
            elif 'message' in review:
                print(review['message'])
        
        elif subcommand == 'commit' and len(args) > 1:
            if not ai.enabled:
                print("❌ AI features disabled")
                return
            
            repo = args[1]
            print("🚀 Auto-committing...\n")
            
            success = git_assistant.auto_commit(repo)
            if not success:
                print("❌ Commit failed")
        
        else:
            print("Unknown git command or missing repo path")
    
    def show_stats(self, args):
        """Show database statistics"""
        stats = db.get_stats()
        
        print("📊 CodeMind Statistics")
        print("=" * 50)
        print(f"Total Files Indexed:    {stats['total_files']}")
        print(f"Programming Languages:  {stats['languages']}")
        print(f"Learned Patterns:       {stats['learned_patterns']}")
        print(f"Knowledge Base Entries: {stats['knowledge_entries']}")
        print(f"Total Lines of Code:    {stats['total_lines']:,}")
        print(f"Total Size:             {stats['total_size_bytes'] / 1024 / 1024:.2f} MB")
        print("=" * 50)
    
    def show_help(self):
        """Show help message"""
        print("""
╔═══════════════════════════════════════════════════════════╗
║                       CodeMind                            ║
║              AI-Powered Code Assistant                    ║
╚═══════════════════════════════════════════════════════════╝

SETUP:
  codemind setup                    Initial setup wizard
  codemind add <directory>          Add directory to watch
  codemind remove <directory>       Remove directory
  codemind list                     List watched directories

INDEXING:
  codemind start                    Start indexing and watching

SEARCH:
  codemind search <query>           Search through code
  codemind ask <question>           Ask AI about your code

CODE ANALYSIS:
  codemind review <file>            AI code review
  codemind patterns                 Show learned patterns
  codemind similar <file>           Find similar code
  codemind convert <file> to <lang> Convert code language

GIT:
  codemind git status <repo>        Git status
  codemind git message <repo>       Generate commit message
  codemind git review <repo>        Review changes
  codemind git commit <repo>        Auto-commit with AI

OTHER:
  codemind stats                    Show statistics
  codemind help                     Show this help

Examples:
  codemind search "authentication logic"
  codemind ask "where is the user login implemented?"
  codemind review src/main.py
  codemind convert script.py to JavaScript
  codemind git commit /path/to/repo
        """)

def main():
    """Main entry point"""
    cli = CLI()
    cli.run(sys.argv[1:])

if __name__ == "__main__":
    main()
