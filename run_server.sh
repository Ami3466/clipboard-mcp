#!/bin/bash
# Clayboard MCP - Minimal launcher script

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Try to find uvx in common locations
if command -v uvx &> /dev/null; then
    UVX_CMD="uvx"
elif [ -x "$HOME/.local/bin/uvx" ]; then
    UVX_CMD="$HOME/.local/bin/uvx"
elif [ -x "$HOME/.cargo/bin/uvx" ]; then
    UVX_CMD="$HOME/.cargo/bin/uvx"
else
    echo "Error: uvx not found. Please install uv first:"
    echo "  curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

# Run the server
exec "$UVX_CMD" --with pyperclip fastmcp run "$SCRIPT_DIR/clipboard_server.py"
