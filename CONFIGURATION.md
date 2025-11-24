# Clayboard MCP - Configuration Guide

## Simplified Configuration (Recommended)

The configuration is now **minimal and clean** using wrapper scripts.

### Before (8 lines)
```json
{
  "mcpServers": {
    "clayboard": {
      "command": "uv",
      "args": [
        "run",
        "--with",
        "fastmcp",
        "--with",
        "pyperclip",
        "fastmcp",
        "run",
        "/path/to/clipboard_server.py"
      ]
    }
  }
}
```

### After (3 lines)
```json
{
  "mcpServers": {
    "clayboard": {
      "command": "/path/to/clipboard-mcp/run_server.sh"
    }
  }
}
```

---

## How It Works

### The Wrapper Scripts

**macOS/Linux: `run_server.sh`**
```bash
#!/bin/bash
exec uvx --with pyperclip fastmcp run "$(dirname "$0")/clipboard_server.py"
```

**Windows: `run_server.bat`**
```bat
@echo off
uvx --with pyperclip fastmcp run "%~dp0clipboard_server.py"
```

These wrapper scripts:
- Use `uvx` (uv's execute command) instead of `uv run`
- Automatically handle dependencies (fastmcp, pyperclip)
- Use relative paths to find `clipboard_server.py`
- Require only one line in Claude config instead of 8

---

## Setup Instructions

### Automatic Setup (Recommended)

**macOS/Linux:**
```bash
cd clipboard-mcp
./setup_mac.sh
```

**Windows:**
```powershell
cd clipboard-mcp
.\setup_windows.ps1
```

The setup scripts will:
1. Create the wrapper scripts
2. Generate the minimal configuration
3. Write it to the correct location
4. Back up any existing config

### Manual Setup

If you prefer to configure manually:

1. **Get the absolute path:**
   ```bash
   cd clipboard-mcp
   pwd
   ```

2. **Open Claude Desktop config:**
   - **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
   - **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
   - **Linux:** `~/.config/Claude/claude_desktop_config.json`

3. **Add the configuration:**

   **macOS/Linux:**
   ```json
   {
     "mcpServers": {
       "clayboard": {
         "command": "/ABSOLUTE/PATH/TO/clipboard-mcp/run_server.sh"
       }
     }
   }
   ```

   **Windows:**
   ```json
   {
     "mcpServers": {
       "clayboard": {
         "command": "C:\\ABSOLUTE\\PATH\\TO\\clipboard-mcp\\run_server.bat"
       }
     }
   }
   ```

4. **Restart Claude Desktop** (Quit completely and reopen)

---

## Verification

After configuration, test that it works:

1. Open Claude Desktop
2. Type: `What tools do you have access to?`
3. Look for these 4 tools:
   - read_clipboard
   - write_clipboard
   - get_clipboard_history
   - wait_for_clipboard_change

---

## Troubleshooting

### Tools not appearing

**Check 1:** Did you restart Claude Desktop completely?
- **macOS:** Press `Cmd+Q` (not just close window)
- **Windows:** Right-click taskbar icon → Quit
- **Linux:** Quit from menu

**Check 2:** Is the path absolute (not relative)?
```bash
# This is WRONG (relative path):
"command": "run_server.sh"

# This is CORRECT (absolute path):
"command": "/Users/amit/CascadeProjects/windsurf-project/clipboard-mcp/run_server.sh"
```

**Check 3:** Is `uvx` available?
```bash
# Check if uv is installed:
uv --version

# If not, install it:
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Check 4:** Are the wrapper scripts executable?
```bash
# macOS/Linux only:
chmod +x run_server.sh
```

### Still not working?

Check Claude Desktop logs:
- **macOS:** `~/Library/Logs/Claude/mcp*.log`
- **Windows:** `%APPDATA%\Claude\logs\`

Look for errors related to "clayboard" or "clipboard".

---

## Why This Approach?

### Benefits of Wrapper Scripts

1. **Minimal config:** 3 lines instead of 8
2. **Easier to read:** Just a path to a script
3. **Portable:** Scripts handle dependencies automatically
4. **Maintainable:** Update dependencies in one place (the script)
5. **Less error-prone:** Fewer places for typos

### Using `uvx` vs `uv run`

**Old approach (uv run):**
- Requires 8 lines in config
- Dependencies listed in Claude config
- Hard to read and maintain

**New approach (uvx):**
- Requires 1 line in config
- Dependencies in the wrapper script
- Clean and simple

---

## Advanced: Alternative Configurations

If you prefer not to use wrapper scripts, you can still use the verbose config:

```json
{
  "mcpServers": {
    "clayboard": {
      "command": "uvx",
      "args": [
        "--with",
        "pyperclip",
        "fastmcp",
        "run",
        "/ABSOLUTE/PATH/TO/clipboard_server.py"
      ]
    }
  }
}
```

This is 5 lines instead of 8, but wrapper scripts are still cleaner.

---

## Summary

- **Minimal config:** Just point to `run_server.sh` (or `.bat` on Windows)
- **Automatic setup:** Use `setup_mac.sh` or `setup_windows.ps1`
- **Manual setup:** Copy wrapper scripts and update Claude config
- **Verification:** Check for 4 tools in Claude Desktop

**That's it!** Your Claude Desktop now has minimal, clean clipboard access.
