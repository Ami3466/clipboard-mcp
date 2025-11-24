#!/bin/bash
# Quick Publish Script for clipboard-mcp
# Run this script to publish to GitHub and npm

set -e

echo "================================================================================"
echo "                   CLIPBOARD-MCP PUBLISHING SCRIPT"
echo "================================================================================"
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo -e "${BLUE}Step 1: Initialize Git Repository${NC}"
if [ -d ".git" ]; then
    echo "  ⚠️  Git repository already exists. Skipping git init."
else
    git init
    echo "  ✅ Git repository initialized"
fi

echo ""
echo -e "${BLUE}Step 2: Add all files to git${NC}"
git add .
echo "  ✅ All files staged"

echo ""
echo -e "${BLUE}Step 3: Create initial commit${NC}"
git commit -m "Initial commit: clipboard-mcp v1.0.0

- Cross-platform clipboard MCP server
- 4 essential tools: read, write, history, wait
- Automatic history tracking (15 items)
- Interactive clipboard waiting
- Comprehensive test suite (9/9 passed)
- Setup scripts for macOS and Windows
" || echo "  ⚠️  Commit already exists or no changes to commit"

echo ""
echo -e "${BLUE}Step 4: Add GitHub remote${NC}"
if git remote | grep -q '^origin$'; then
    echo "  ⚠️  Remote 'origin' already exists. Skipping."
else
    git remote add origin https://github.com/Ami3466/clipboard-mcp.git
    echo "  ✅ Remote 'origin' added"
fi

echo ""
echo -e "${BLUE}Step 5: Set main branch${NC}"
git branch -M main
echo "  ✅ Branch renamed to 'main'"

echo ""
echo -e "${YELLOW}═══════════════════════════════════════════════════════════════════════════════${NC}"
echo -e "${YELLOW}IMPORTANT: Make sure you've created the GitHub repository first!${NC}"
echo -e "${YELLOW}Go to: https://github.com/new${NC}"
echo -e "${YELLOW}Repository name: clipboard-mcp${NC}"
echo -e "${YELLOW}Description: A minimalist, production-ready Model Context Protocol server${NC}"
echo -e "${YELLOW}             that gives Claude Desktop seamless access to your system clipboard${NC}"
echo -e "${YELLOW}             with automatic history tracking${NC}"
echo -e "${YELLOW}═══════════════════════════════════════════════════════════════════════════════${NC}"
echo ""
read -p "Have you created the GitHub repository? (y/n) " -n 1 -r
echo ""
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "  ⚠️  Please create the repository first, then run this script again."
    exit 1
fi

echo ""
echo -e "${BLUE}Step 6: Push to GitHub${NC}"
git push -u origin main
echo "  ✅ Code pushed to GitHub"

echo ""
echo -e "${BLUE}Step 7: Create release tag${NC}"
git tag -a v1.0.0 -m "Release v1.0.0" 2>/dev/null || echo "  ⚠️  Tag v1.0.0 already exists"
git push origin v1.0.0 2>/dev/null || echo "  ⚠️  Tag already pushed"
echo "  ✅ Release tag created and pushed"

echo ""
echo -e "${GREEN}═══════════════════════════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}GitHub Publishing Complete!${NC}"
echo -e "${GREEN}Repository: https://github.com/Ami3466/clipboard-mcp${NC}"
echo -e "${GREEN}═══════════════════════════════════════════════════════════════════════════════${NC}"

echo ""
echo -e "${BLUE}Step 8: npm Publishing${NC}"
echo ""
read -p "Do you want to publish to npm now? (y/n) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo "  Checking npm login status..."
    if npm whoami &> /dev/null; then
        echo "  ✅ Already logged in to npm as: $(npm whoami)"
    else
        echo "  Please login to npm:"
        npm login
    fi

    echo ""
    echo "  Publishing to npm..."
    npm publish --access public

    echo ""
    echo -e "${GREEN}═══════════════════════════════════════════════════════════════════════════════${NC}"
    echo -e "${GREEN}npm Publishing Complete!${NC}"
    echo -e "${GREEN}Package: https://www.npmjs.com/package/clipboard-mcp${NC}"
    echo -e "${GREEN}═══════════════════════════════════════════════════════════════════════════════${NC}"
else
    echo "  ⚠️  Skipping npm publish. You can publish later with: npm publish --access public"
fi

echo ""
echo -e "${GREEN}═══════════════════════════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}ALL DONE! 🚀${NC}"
echo -e "${GREEN}═══════════════════════════════════════════════════════════════════════════════${NC}"
echo ""
echo "Next steps:"
echo "  1. Add topics to GitHub: mcp, model-context-protocol, claude, clipboard,"
echo "     clipboard-manager, clipboard-history, ai-tools, llm, anthropic, python,"
echo "     fastmcp, cross-platform"
echo "  2. Verify package on npm: https://www.npmjs.com/package/clipboard-mcp"
echo "  3. Share with the community!"
echo ""
echo "================================================================================"
