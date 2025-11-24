# Clayboard MCP MCP Server - Windows Setup Script
# This script automates the installation and configuration for Windows
# Run this in PowerShell as Administrator

$ErrorActionPreference = "Stop"

Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host "  Clayboard MCP MCP Server - Windows Setup" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host ""

# Get the absolute path of the script directory
$SCRIPT_DIR = Split-Path -Parent $MyInvocation.MyCommand.Path
Write-Host "📁 Project Directory: $SCRIPT_DIR" -ForegroundColor Yellow
Write-Host ""

# Check if uv is installed
Write-Host "🔍 Checking for uv package manager..." -ForegroundColor Yellow
try {
    $uvVersion = uv --version 2>$null
    Write-Host "✅ uv is already installed: $uvVersion" -ForegroundColor Green
} catch {
    Write-Host "⚠️  uv not found. Installing uv..." -ForegroundColor Yellow

    # Install uv for Windows
    Write-Host "Downloading uv installer..." -ForegroundColor Yellow
    Invoke-RestMethod -Uri "https://astral.sh/uv/install.ps1" | Invoke-Expression

    Write-Host "✅ uv installed successfully" -ForegroundColor Green
    Write-Host ""
    Write-Host "⚠️  Please restart PowerShell and run this script again." -ForegroundColor Yellow
    Write-Host "   Or reload your PATH: `$env:Path = [System.Environment]::GetEnvironmentVariable('Path','Machine')" -ForegroundColor Yellow
    exit 0
}
Write-Host ""

# Test dependencies
Write-Host "🧪 Testing Python dependencies..." -ForegroundColor Yellow
try {
    $testResult = uv run --with fastmcp --with pyperclip python -c "import fastmcp, pyperclip; print('✅ Dependencies OK')" 2>&1
    Write-Host "✅ All dependencies are available" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Installing dependencies..." -ForegroundColor Yellow
    uv pip install fastmcp pyperclip
}
Write-Host ""

# Test the server
Write-Host "🧪 Testing clipboard server..." -ForegroundColor Yellow
try {
    $serverTest = uv run --with fastmcp --with pyperclip python -c @"
from clipboard_server import mcp
print('✅ Server imports successfully')
print(f'✅ Found {len(mcp._tool_manager._tools)} tools')
"@ 2>&1
    Write-Host "✅ Server test passed" -ForegroundColor Green
} catch {
    Write-Host "❌ Server test failed. Check clipboard_server.py exists." -ForegroundColor Red
    exit 1
}
Write-Host ""

# Create Claude Desktop config directory if it doesn't exist
$CONFIG_DIR = "$env:APPDATA\Claude"
$CONFIG_FILE = "$CONFIG_DIR\claude_desktop_config.json"

Write-Host "📝 Setting up Claude Desktop configuration..." -ForegroundColor Yellow
if (-not (Test-Path $CONFIG_DIR)) {
    New-Item -ItemType Directory -Path $CONFIG_DIR -Force | Out-Null
}

# Create backup if config already exists
if (Test-Path $CONFIG_FILE) {
    $timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
    $BACKUP_FILE = "$CONFIG_FILE.backup.$timestamp"
    Write-Host "⚠️  Backing up existing config to: $BACKUP_FILE" -ForegroundColor Yellow
    Copy-Item $CONFIG_FILE $BACKUP_FILE
}

# Generate the configuration (escape backslashes for JSON)
$escapedPath = $SCRIPT_DIR.Replace('\', '\\') + '\\run_server.bat'

$configContent = @"
{
  "mcpServers": {
    "clayboard": {
      "command": "$escapedPath"
    }
  }
}
"@

$configContent | Out-File -FilePath $CONFIG_FILE -Encoding UTF8
Write-Host "✅ Configuration written to: $CONFIG_FILE" -ForegroundColor Green
Write-Host ""

# Display the configuration
Write-Host "📋 Your Claude Desktop configuration:" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Get-Content $CONFIG_FILE
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host ""

# Final instructions
Write-Host "✅ Setup Complete!" -ForegroundColor Green
Write-Host ""
Write-Host "📋 Next Steps:" -ForegroundColor Cyan
Write-Host "   1. Restart Claude Desktop completely (Quit and reopen)" -ForegroundColor White
Write-Host "   2. Open a new conversation in Claude" -ForegroundColor White
Write-Host "   3. Look for the 🔨 hammer icon (MCP tools available)" -ForegroundColor White
Write-Host "   4. Test with: 'What tools do you have access to?'" -ForegroundColor White
Write-Host ""
Write-Host "🧪 To test the server locally before using Claude:" -ForegroundColor Cyan
Write-Host "   cd $SCRIPT_DIR" -ForegroundColor White
Write-Host "   uv run --with fastmcp --with pyperclip fastmcp dev clipboard_server.py" -ForegroundColor White
Write-Host ""
Write-Host "📖 Example prompts to try in Claude:" -ForegroundColor Cyan
Write-Host "   • 'What's in my clipboard?'" -ForegroundColor White
Write-Host "   • 'Copy this text to my clipboard: Hello World'" -ForegroundColor White
Write-Host "   • 'Read my clipboard and fix any typos'" -ForegroundColor White
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
