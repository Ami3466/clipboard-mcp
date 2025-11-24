#!/bin/bash

# Clayboard MCP MCP Server - macOS Setup Script
# This script automates the installation and configuration for macOS

set -e  # Exit on error

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Clayboard MCP MCP Server - macOS Setup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Get the absolute path of the script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
echo "📁 Project Directory: $SCRIPT_DIR"
echo ""

# Check if uv is installed
echo "🔍 Checking for uv package manager..."
if ! command -v uv &> /dev/null; then
    echo "⚠️  uv not found. Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    echo "✅ uv installed successfully"
    echo ""
    echo "⚠️  Please restart your terminal and run this script again."
    echo "   Or run: source $HOME/.cargo/env"
    exit 0
else
    echo "✅ uv is already installed"
fi
echo ""

# Test dependencies
echo "🧪 Testing Python dependencies..."
if uv run --with fastmcp --with pyperclip python -c "import fastmcp, pyperclip; print('✅ Dependencies OK')" 2>/dev/null; then
    echo "✅ All dependencies are available"
else
    echo "⚠️  Installing dependencies..."
    uv pip install fastmcp pyperclip
fi
echo ""

# Test the server
echo "🧪 Testing clipboard server..."
if uv run --with fastmcp --with pyperclip python -c "
from clipboard_server import mcp
print('✅ Server imports successfully')
print(f'✅ Found {len(mcp._tool_manager._tools)} tools')
" 2>/dev/null; then
    echo "✅ Server test passed"
else
    echo "❌ Server test failed. Check clipboard_server.py exists."
    exit 1
fi
echo ""

# Create Claude Desktop config directory if it doesn't exist
CONFIG_DIR="$HOME/Library/Application Support/Claude"
CONFIG_FILE="$CONFIG_DIR/claude_desktop_config.json"

echo "📝 Setting up Claude Desktop configuration..."
mkdir -p "$CONFIG_DIR"

# Create backup if config already exists
if [ -f "$CONFIG_FILE" ]; then
    BACKUP_FILE="$CONFIG_FILE.backup.$(date +%Y%m%d_%H%M%S)"
    echo "⚠️  Backing up existing config to: $BACKUP_FILE"
    cp "$CONFIG_FILE" "$BACKUP_FILE"
fi

# Generate the configuration
cat > "$CONFIG_FILE" << EOF
{
  "mcpServers": {
    "clayboard": {
      "command": "$SCRIPT_DIR/run_server.sh"
    }
  }
}
EOF

echo "✅ Configuration written to: $CONFIG_FILE"
echo ""

# Display the configuration
echo "📋 Your Claude Desktop configuration:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
cat "$CONFIG_FILE"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Final instructions
echo "✅ Setup Complete!"
echo ""
echo "📋 Next Steps:"
echo "   1. Restart Claude Desktop completely (Quit and reopen)"
echo "   2. Open a new conversation in Claude"
echo "   3. Look for the 🔨 hammer icon (MCP tools available)"
echo "   4. Test with: 'What tools do you have access to?'"
echo ""
echo "🧪 To test the server locally before using Claude:"
echo "   cd $SCRIPT_DIR"
echo "   uv run --with fastmcp --with pyperclip fastmcp dev clipboard_server.py"
echo ""
echo "📖 Example prompts to try in Claude:"
echo "   • 'What's in my clipboard?'"
echo "   • 'Copy this text to my clipboard: Hello World'"
echo "   • 'Read my clipboard and fix any typos'"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
