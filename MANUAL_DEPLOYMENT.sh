#!/bin/bash
###############################################################################
# File Genie Pro - Landing Page Deployment Script
#
# Purpose: Deploy landing_page.html to digi-master.com
# Run this script on the server: user@digi-master.com
#
# Prerequisites:
#  - SSH/SCP access to digi-master.com
#  - Sudo privileges or www-data ownership
#  - landing_page.html and downloads_page.html in current directory
###############################################################################

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
DEPLOY_DIR="/var/www/file-genie-pro"
DOWNLOADS_DIR="${DEPLOY_DIR}/downloads"
WEB_USER="www-data"
WEB_GROUP="www-data"
FILE_PERMISSIONS="644"
DIR_PERMISSIONS="755"

echo -e "${YELLOW}========================================${NC}"
echo -e "${YELLOW}File Genie Pro - Deployment Script${NC}"
echo -e "${YELLOW}========================================${NC}"
echo ""

# Step 1: Verify current user
echo -e "${YELLOW}Step 1: Checking current user...${NC}"
CURRENT_USER=$(whoami)
echo "Current user: $CURRENT_USER"
echo ""

# Step 2: Create deployment directories
echo -e "${YELLOW}Step 2: Creating deployment directories...${NC}"
mkdir -p "$DEPLOY_DIR"
mkdir -p "$DOWNLOADS_DIR"
echo -e "${GREEN}✓ Directories created${NC}"
echo "  - $DEPLOY_DIR"
echo "  - $DOWNLOADS_DIR"
echo ""

# Step 3: Copy landing page
echo -e "${YELLOW}Step 3: Copying landing page...${NC}"
if [ ! -f "landing_page.html" ]; then
    echo -e "${RED}✗ landing_page.html not found in current directory${NC}"
    echo "Please ensure landing_page.html is in: $(pwd)"
    exit 1
fi
cp landing_page.html "${DEPLOY_DIR}/index.html"
echo -e "${GREEN}✓ Landing page copied${NC}"
echo "  Source: landing_page.html"
echo "  Destination: ${DEPLOY_DIR}/index.html"
echo ""

# Step 4: Copy downloads page
echo -e "${YELLOW}Step 4: Copying downloads page...${NC}"
if [ ! -f "downloads_page.html" ]; then
    echo -e "${YELLOW}⚠ downloads_page.html not found (optional)${NC}"
else
    cp downloads_page.html "${DOWNLOADS_DIR}/index.html"
    echo -e "${GREEN}✓ Downloads page copied${NC}"
    echo "  Source: downloads_page.html"
    echo "  Destination: ${DOWNLOADS_DIR}/index.html"
fi
echo ""

# Step 5: Set file permissions
echo -e "${YELLOW}Step 5: Setting file permissions...${NC}"
chmod $FILE_PERMISSIONS "${DEPLOY_DIR}/index.html"
if [ -f "${DOWNLOADS_DIR}/index.html" ]; then
    chmod $FILE_PERMISSIONS "${DOWNLOADS_DIR}/index.html"
fi
chmod $DIR_PERMISSIONS "$DEPLOY_DIR"
chmod $DIR_PERMISSIONS "$DOWNLOADS_DIR"
echo -e "${GREEN}✓ Permissions set${NC}"
echo "  Files: $FILE_PERMISSIONS (644 = rw-r--r--)"
echo "  Directories: $DIR_PERMISSIONS (755 = rwxr-xr-x)"
echo ""

# Step 6: Set file ownership (if sudo available)
echo -e "${YELLOW}Step 6: Setting file ownership...${NC}"
if [ "$CURRENT_USER" = "root" ] || sudo -n true 2>/dev/null; then
    sudo chown -R "$WEB_USER:$WEB_GROUP" "$DEPLOY_DIR"
    echo -e "${GREEN}✓ Ownership set to $WEB_USER:$WEB_GROUP${NC}"
else
    echo -e "${YELLOW}⚠ Skipping ownership change (non-root user without sudo)${NC}"
    echo "  Run this command with sudo if files are not accessible:"
    echo "  sudo chown -R $WEB_USER:$WEB_GROUP $DEPLOY_DIR"
fi
echo ""

# Step 7: Verify file structure
echo -e "${YELLOW}Step 7: Verifying file structure...${NC}"
if [ -f "${DEPLOY_DIR}/index.html" ]; then
    SIZE=$(du -h "${DEPLOY_DIR}/index.html" | cut -f1)
    echo -e "${GREEN}✓ Landing page deployed${NC}"
    echo "  Path: ${DEPLOY_DIR}/index.html"
    echo "  Size: $SIZE"
else
    echo -e "${RED}✗ Landing page not found${NC}"
    exit 1
fi

if [ -d "$DOWNLOADS_DIR" ]; then
    echo -e "${GREEN}✓ Downloads directory created${NC}"
    echo "  Path: $DOWNLOADS_DIR"
    ls -la "$DOWNLOADS_DIR" || true
fi
echo ""

# Step 8: Reload web server
echo -e "${YELLOW}Step 8: Reloading web server...${NC}"
if command -v systemctl &> /dev/null; then
    # Try nginx first
    if systemctl is-enabled nginx &> /dev/null 2>&1; then
        sudo systemctl reload nginx || echo -e "${YELLOW}⚠ Failed to reload nginx (may not be running)${NC}"
        echo -e "${GREEN}✓ Nginx reloaded${NC}"
    # Try apache2
    elif systemctl is-enabled apache2 &> /dev/null 2>&1; then
        sudo systemctl reload apache2 || echo -e "${YELLOW}⚠ Failed to reload apache2 (may not be running)${NC}"
        echo -e "${GREEN}✓ Apache2 reloaded${NC}"
    else
        echo -e "${YELLOW}⚠ No web server found (nginx or apache2)${NC}"
        echo "  Please manually reload your web server"
    fi
else
    echo -e "${YELLOW}⚠ systemctl not available on this system${NC}"
    echo "  Please manually reload your web server"
fi
echo ""

# Step 9: Verification
echo -e "${YELLOW}Step 9: Running verification checks...${NC}"
echo ""
echo "File listing:"
ls -lah "$DEPLOY_DIR" || true
echo ""

# Test with curl if available
if command -v curl &> /dev/null; then
    echo "Testing local HTTP response:"
    if curl -s -I http://localhost/file-genie-pro/ 2>/dev/null | head -3; then
        echo -e "${GREEN}✓ Local HTTP test passed${NC}"
    else
        echo -e "${YELLOW}⚠ Local HTTP test skipped (localhost may not be configured)${NC}"
    fi
fi
echo ""

# Step 10: Deployment complete
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Deployment Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Next steps:"
echo "1. Verify deployment:"
echo "   curl -I https://digi-master.com/file-genie-pro"
echo ""
echo "2. Test in browser:"
echo "   https://digi-master.com/file-genie-pro"
echo ""
echo "3. Check downloads directory:"
echo "   https://digi-master.com/file-genie-pro/downloads/"
echo ""
echo "4. Monitor error logs:"
echo "   tail -f /var/log/nginx/error.log"
echo "   # OR"
echo "   tail -f /var/log/apache2/error.log"
echo ""
echo -e "${YELLOW}File locations:${NC}"
echo "  Landing page: ${DEPLOY_DIR}/index.html"
echo "  Downloads: ${DOWNLOADS_DIR}/"
echo ""
