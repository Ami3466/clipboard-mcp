# Configuration Examples

This folder contains example configuration files for different platforms.

## Usage

1. **Choose your platform:**
   - `mac_config.json` - For macOS
   - `windows_config.json` - For Windows

2. **Copy the content** from the appropriate file

3. **Replace the placeholder path** with your actual absolute path:
   - Get your path by running `pwd` (Mac/Linux) or `(Get-Location).Path` (Windows PowerShell) in the `clipboard-mcp-server` directory

4. **Paste into your Claude Desktop config:**
   - **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
   - **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

5. **Restart Claude Desktop** completely

## Tip

Use the automated setup scripts instead of manual configuration:
- **macOS/Linux:** Run `./setup_mac.sh`
- **Windows:** Run `.\setup_windows.ps1`

The scripts will automatically detect your path and configure everything for you.
