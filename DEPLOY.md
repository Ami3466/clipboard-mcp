# 🚀 Clayboard MCP - Deployment Guide

Complete step-by-step guide to deploy Clayboard MCP to Claude Desktop.

---

## ✅ Pre-Deployment Checklist

- [ ] macOS, Windows, or Linux system
- [ ] Claude Desktop installed
- [ ] Terminal/PowerShell access
- [ ] 5 minutes of time

---

## 📦 Step 1: Navigate to Project

```bash
cd /Users/amit/CascadeProjects/windsurf-project/clipboard-mcp
```

(Or wherever you cloned this project)

---

## 🔧 Step 2: Run Setup Script

### macOS/Linux
```bash
./setup_mac.sh
```

### Windows
```powershell
.\setup_windows.ps1
```

**What the script does:**
1. Checks for `uv` package manager (installs if needed)
2. Tests Python dependencies (fastmcp, pyperclip)
3. Auto-generates Claude Desktop config
4. Backs up existing config (if any)
5. Writes config to correct location

---

## 🔄 Step 3: Restart Claude Desktop

**IMPORTANT:** You MUST completely quit Claude Desktop:

- **macOS:** Press `Cmd+Q` (don't just close the window!)
- **Windows:** Right-click taskbar icon → Quit
- **Linux:** Quit from menu (not just close)

Then reopen Claude Desktop.

---

## ✅ Step 4: Verify Installation

### Check 1: Tool Availability
Open Claude Desktop and type:
```
What tools do you have access to?
```

You should see these 4 tools:
- read_clipboard
- write_clipboard
- get_clipboard_history
- wait_for_clipboard_change

### Check 2: Test Read
Copy something (anything) to your clipboard, then ask:
```
What's in my clipboard?
```

Claude should read and show your clipboard content.

### Check 3: Test Wait (THE MAGIC!)
Type:
```
Wait for me to copy the word "SUCCESS"
```

Claude will call `wait_for_clipboard_change()`. Now copy the word "SUCCESS" and Claude should automatically continue!

---

## 🐛 Troubleshooting

### Issue: Tools not appearing

**Solution 1:** Restart Claude Desktop again (completely quit!)

**Solution 2:** Check config file location:
- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

Open the file and verify:
```json
{
  "mcpServers": {
    "clayboard": {
      "command": "/absolute/path/to/run_server.sh"
    }
  }
}
```

**Solution 3:** Check the path is absolute (not relative):
```bash
cd clipboard-mcp
pwd  # Copy this EXACT path into config
```

### Issue: `Module not found: fastmcp`

**Solution:**
```bash
pip install fastmcp pyperclip
```

### Issue: Linux clipboard not working

**Solution:**
```bash
sudo apt install xclip
```

### Issue: Wait timeout always triggers

**Solution:** Test your clipboard manually:
```bash
# macOS
echo "test" | pbcopy
pbpaste

# Windows (PowerShell)
Set-Clipboard "test"
Get-Clipboard
```

---

## 📊 What's Installed

### Files Created
- `clipboard_server.py` (337 lines)
- Claude Desktop config (auto-generated)

### Config Location
- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

### Backup Created
If you had an existing config, a backup was created:
- `claude_desktop_config.json.backup.YYYYMMDD_HHMMSS`

---

## 🎯 Quick Test Commands

Once installed, try these in Claude Desktop:

### Test 1: Basic Read
```
Copy "Hello Clayboard!" to your clipboard, then:
"What's in my clipboard?"
```

### Test 2: History
```
Copy a few different things, then:
"Show me my clipboard history"
```

### Test 3: Interactive Wait
```
"Wait for me to copy an error message"
[copy something]
```

---

## 📝 Configuration Reference

### Your Current Config
Located at: `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "clayboard": {
      "command": "/Users/amit/CascadeProjects/windsurf-project/clipboard-mcp/run_server.sh"
    }
  }
}
```

**Path must be absolute!** Change `/Users/amit/...` to your actual path to `run_server.sh`.

---

## 🔒 Security Notes

- ✅ All clipboard operations are local (no network calls)
- ✅ History is in-memory only (cleared on restart)
- ✅ No deletion tools (can't accidentally lose data)
- ✅ Logs don't contain full clipboard content

---

## ✅ Post-Deployment

### You're Done!

Clayboard MCP is now installed and ready to use. Try it out!

### Example Workflows

**Debugging:**
```
"I'm about to copy an error, wait for it"
[copy error]
"Got it! Here's the fix..."
```

**Time Machine:**
```
"Show my clipboard history"
"What was the API key I copied 10 minutes ago?"
```

**Multi-Step:**
```
"I have 3 config files to compare"
"Copy the first, I'll wait"
[copy file 1]
"Got it, copy the second"
```

---

## 🎉 Success!

**Clayboard MCP is now running!**

Enjoy seamless clipboard access with history and interactive waiting!

---

**Need help?** Check [README.md](README.md) for full documentation.
