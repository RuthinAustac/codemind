#!/bin/bash

# CodeMind Installation Script

echo "╔═══════════════════════════════════════════════════════════╗"
echo "║                   CodeMind Installer                      ║"
echo "║            AI-Powered Code Assistant                      ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo ""

# Check Python version
echo "🔍 Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "✅ Found Python $PYTHON_VERSION"

# Check if pip is available
echo "🔍 Checking pip..."
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip is not installed. Please install pip."
    exit 1
fi
echo "✅ pip is available"

# Install requirements
echo ""
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Make codemind.py executable
echo ""
echo "🔧 Setting up executable..."
chmod +x codemind.py

# Create symbolic link (optional)
echo ""
read -p "Create system-wide 'codemind' command? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    INSTALL_DIR="/usr/local/bin"
    SCRIPT_PATH="$(pwd)/codemind.py"
    
    if [ -w "$INSTALL_DIR" ]; then
        ln -sf "$SCRIPT_PATH" "$INSTALL_DIR/codemind"
        echo "✅ Created 'codemind' command"
        echo "   You can now run 'codemind' from anywhere!"
    else
        echo "⚠️  Need sudo access to install system-wide"
        sudo ln -sf "$SCRIPT_PATH" "$INSTALL_DIR/codemind"
        if [ $? -eq 0 ]; then
            echo "✅ Created 'codemind' command"
        else
            echo "❌ Failed to create system command"
            echo "   You can still run: python3 codemind.py"
        fi
    fi
else
    echo "⏭️  Skipped system-wide installation"
    echo "   Run with: python3 codemind.py"
fi

# Run setup wizard
echo ""
read -p "Run setup wizard now? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python3 codemind.py setup
fi

echo ""
echo "╔═══════════════════════════════════════════════════════════╗"
echo "║               Installation Complete! 🎉                   ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo ""
echo "Next steps:"
echo "  1. Get a free Gemini API key: https://makersuite.google.com/app/apikey"
echo "  2. Run: python3 codemind.py setup"
echo "  3. Add your code directories"
echo "  4. Start indexing: python3 codemind.py start"
echo ""
echo "Documentation: README.md"
echo "Help: python3 codemind.py help"
echo ""
