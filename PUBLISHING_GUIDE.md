# Publishing Guide for clipboard-mcp

## Pre-Publishing Checklist

### 1. GitHub Repository Setup

- [ ] Create new repository at https://github.com/Ami3466/clipboard-mcp
- [ ] Initialize with the LICENSE file (MIT)
- [ ] Add all project files
- [ ] Create initial commit
- [ ] Push to main branch

### 2. GitHub Repository Configuration

- [ ] Add repository description: "A minimalist, production-ready Model Context Protocol server that gives Claude Desktop seamless access to your system clipboard with automatic history tracking"
- [ ] Add topics/tags:
  - mcp
  - model-context-protocol
  - claude
  - clipboard
  - clipboard-manager
  - clipboard-history
  - ai-tools
  - llm
  - anthropic
  - python
  - fastmcp
  - cross-platform

### 3. npm Publishing Steps

#### First Time Setup
```bash
# Login to npm (if not already logged in)
npm login

# Verify you're logged in
npm whoami
```

#### Publishing
```bash
# Navigate to project directory
cd /Users/amit/CascadeProjects/windsurf-project/clayboard-mcp

# Verify package.json is correct
cat package.json

# Test the package locally
npm pack

# Publish to npm
npm publish --access public
```

### 4. Post-Publishing

- [ ] Verify package on npm: https://www.npmjs.com/package/clipboard-mcp
- [ ] Test installation: `npm install -g clipboard-mcp`
- [ ] Update README on GitHub with npm installation instructions
- [ ] Create a GitHub release matching the npm version (v1.0.0)
- [ ] Add release notes

## Version Management

Current version: **1.0.0**

To publish a new version:
```bash
# For patch updates (1.0.0 -> 1.0.1)
npm version patch

# For minor updates (1.0.0 -> 1.1.0)
npm version minor

# For major updates (1.0.0 -> 2.0.0)
npm version major

# Then publish
npm publish
```

## Testing Before Publishing

### Local Testing
```bash
# Run test suite
/Users/amit/.local/bin/uvx --with fastmcp --with pyperclip python test_server.py

# Test MCP server
/Users/amit/.local/bin/uvx --with fastmcp --with pyperclip fastmcp dev clipboard_server.py

# Test installation scripts
./setup_mac.sh
```

### Package Testing
```bash
# Create package
npm pack

# Install locally from tarball
npm install -g ./clipboard-mcp-1.0.0.tgz

# Test the installed package
clipboard-mcp --help
```

## GitHub Commands

```bash
# Initialize git repository
cd /Users/amit/CascadeProjects/windsurf-project/clayboard-mcp
git init
git add .
git commit -m "Initial commit: clipboard-mcp v1.0.0

- Cross-platform clipboard MCP server
- 4 essential tools: read, write, history, wait
- Automatic history tracking (15 items)
- Interactive clipboard waiting
- Comprehensive test suite
- Setup scripts for macOS and Windows
"

# Add remote and push
git remote add origin https://github.com/Ami3466/clipboard-mcp.git
git branch -M main
git push -u origin main

# Create release tag
git tag -a v1.0.0 -m "Release v1.0.0"
git push origin v1.0.0
```

## npm Package URL
https://www.npmjs.com/package/clipboard-mcp

## GitHub Repository URL
https://github.com/Ami3466/clipboard-mcp

## Installation Methods After Publishing

### Method 1: npm (Recommended)
```bash
npm install -g clipboard-mcp
cd $(npm root -g)/clipboard-mcp
./setup_mac.sh  # or setup_windows.ps1
```

### Method 2: Git Clone
```bash
git clone https://github.com/Ami3466/clipboard-mcp.git
cd clipboard-mcp
./setup_mac.sh  # or setup_windows.ps1
```

## Support Channels

- GitHub Issues: https://github.com/Ami3466/clipboard-mcp/issues
- npm Package: https://www.npmjs.com/package/clipboard-mcp

## Quality Checklist

- [x] All tests passing (9/9)
- [x] MCP server starts correctly
- [x] All 4 tools registered
- [x] Cross-platform scripts included
- [x] Comprehensive README
- [x] License file (MIT)
- [x] .gitignore configured
- [x] .npmignore configured
- [x] package.json complete
- [x] No security vulnerabilities
- [x] No hardcoded paths
- [x] Documentation complete
