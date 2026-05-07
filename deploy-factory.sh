#!/bin/bash
# File Genie Pro - Autonomous Deployment Factory
# Run this ONCE with your GitHub token, then everything auto-deploys

set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🏭 File Genie Pro - Factory Deployment${NC}"
echo "This script will:"
echo "  1. Create GitHub repo (file-genie-pro)"
echo "  2. Push landing page + backend"
echo "  3. Connect to Vercel"
echo "  4. Auto-deploy to file-genie-pro.digi-master.com"
echo ""

# Step 1: Check GitHub authentication
echo -e "${BLUE}Step 1: GitHub Authentication${NC}"
if ! gh auth status &>/dev/null; then
    echo "❌ GitHub CLI not authenticated"
    echo "Run: gh auth login"
    echo "Then re-run this script"
    exit 1
fi
echo "✅ GitHub authenticated"

# Step 2: Check if repo exists
REPO_NAME="file-genie-pro"
echo -e "${BLUE}Step 2: Checking if $REPO_NAME exists${NC}"

if gh repo view $REPO_NAME &>/dev/null; then
    echo "⚠️  Repo already exists: $REPO_NAME"
    echo "Using existing repo..."
else
    echo "Creating new repo: $REPO_NAME"
    gh repo create $REPO_NAME \
        --description "File Genie Pro - Safe duplicate detection and storage optimization" \
        --public \
        --source=. \
        --remote=origin \
        --push
    echo "✅ Repo created"
fi

# Step 3: Push landing page
echo -e "${BLUE}Step 3: Deploying landing page${NC}"
git add landing_page.html
git commit -m "Deploy: File Genie Pro landing page" || echo "No changes to commit"
git push -u origin main
echo "✅ Landing page pushed"

# Step 4: Vercel deployment info
echo -e "${BLUE}Step 4: Vercel Setup${NC}"
echo "Next steps (manual for now):"
echo "  1. Go to https://vercel.com/new"
echo "  2. Import GitHub repo: $REPO_NAME"
echo "  3. Set Production Domain: file-genie-pro.digi-master.com"
echo "  4. Add Environment Variables (from .env)"
echo "  5. Deploy!"
echo ""
echo "✅ Repository ready at: https://github.com/$(gh api user --jq .login)/$REPO_NAME"

echo -e "${GREEN}🚀 Factory deployment ready!${NC}"
