#!/usr/bin/env python3
"""
Quick test script for CodeMind
Tests basic functionality
"""

import os
import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test that all modules can be imported"""
    print("🔍 Testing imports...")
    
    try:
        import config
        print("  ✅ config")
        
        import database
        print("  ✅ database")
        
        import ai_engine
        print("  ✅ ai_engine")
        
        import indexer
        print("  ✅ indexer")
        
        import git_integration
        print("  ✅ git_integration")
        
        import cli
        print("  ✅ cli")
        
        return True
    except Exception as e:
        print(f"  ❌ Import failed: {e}")
        return False

def test_config():
    """Test configuration system"""
    print("\n🔍 Testing configuration...")
    
    try:
        from config import config
        
        # Test getting config
        watched = config.get('watched_directories', [])
        print(f"  ✅ Config loaded (watched dirs: {len(watched)})")
        
        return True
    except Exception as e:
        print(f"  ❌ Config test failed: {e}")
        return False

def test_database():
    """Test database initialization"""
    print("\n🔍 Testing database...")
    
    try:
        from database import db
        
        # Test stats
        stats = db.get_stats()
        print(f"  ✅ Database initialized")
        print(f"     Files indexed: {stats['total_files']}")
        print(f"     Languages: {stats['languages']}")
        
        return True
    except Exception as e:
        print(f"  ❌ Database test failed: {e}")
        return False

def test_ai():
    """Test AI engine"""
    print("\n🔍 Testing AI engine...")
    
    try:
        from ai_engine import ai
        
        if ai.enabled:
            print("  ✅ AI engine enabled")
            print("     API key configured")
        else:
            print("  ⚠️  AI engine disabled (no API key)")
            print("     This is OK - you can configure it later")
        
        return True
    except Exception as e:
        print(f"  ❌ AI test failed: {e}")
        return False

def test_cli():
    """Test CLI"""
    print("\n🔍 Testing CLI...")
    
    try:
        from cli import CLI
        
        cli_instance = CLI()
        print(f"  ✅ CLI initialized")
        print(f"     Available commands: {len(cli_instance.commands)}")
        
        return True
    except Exception as e:
        print(f"  ❌ CLI test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("╔═══════════════════════════════════════════════════════════╗")
    print("║              CodeMind Test Suite                         ║")
    print("╚═══════════════════════════════════════════════════════════╝\n")
    
    results = []
    
    results.append(("Imports", test_imports()))
    results.append(("Config", test_config()))
    results.append(("Database", test_database()))
    results.append(("AI Engine", test_ai()))
    results.append(("CLI", test_cli()))
    
    print("\n" + "="*60)
    print("Test Results:")
    print("="*60)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name:.<40} {status}")
    
    print("="*60)
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    print(f"\nTotal: {passed_count}/{total_count} tests passed")
    
    if passed_count == total_count:
        print("\n🎉 All tests passed! CodeMind is ready to use.")
        print("\nNext steps:")
        print("  1. Run: python codemind.py setup")
        print("  2. Configure your API key")
        print("  3. Add your code directories")
        print("  4. Start indexing: python codemind.py start")
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
