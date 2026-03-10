#!/bin/bash
# Verification script for goode installation

set -e

GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}Goode Installation Verification${NC}"
echo "=================================="
echo ""

# Check Python version
echo -n "Checking Python version... "
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 11 ]; then
    echo -e "${GREEN}✓${NC} Python $PYTHON_VERSION"
else
    echo -e "${RED}✗${NC} Python $PYTHON_VERSION (requires 3.11+)"
    exit 1
fi

# Check Podman
echo -n "Checking Podman... "
if command -v podman &> /dev/null; then
    PODMAN_VERSION=$(podman --version | awk '{print $3}')
    echo -e "${GREEN}✓${NC} Podman $PODMAN_VERSION"
else
    echo -e "${RED}✗${NC} Podman not found"
    exit 1
fi

# Check Git
echo -n "Checking Git... "
if command -v git &> /dev/null; then
    GIT_VERSION=$(git --version | awk '{print $3}')
    echo -e "${GREEN}✓${NC} Git $GIT_VERSION"
else
    echo -e "${RED}✗${NC} Git not found"
    exit 1
fi

# Check uv
echo -n "Checking uv... "
if command -v uv &> /dev/null; then
    UV_VERSION=$(uv --version | awk '{print $2}')
    echo -e "${GREEN}✓${NC} uv $UV_VERSION"
else
    echo -e "${RED}✗${NC} uv not found (optional but recommended)"
    echo "  Install with: curl -LsSf https://astral.sh/uv/install.sh | sh"
fi

# Check goode installation
echo -n "Checking goode installation... "
if command -v goode &> /dev/null; then
    GOODE_VERSION=$(goode --version 2>&1 | awk '{print $3}')
    echo -e "${GREEN}✓${NC} goode $GOODE_VERSION"
else
    echo -e "${RED}✗${NC} goode not found"
    echo ""
    echo "Install with: uv tool install ."
    echo "Or using pip: pip install ."
    exit 1
fi

# Check goode info
echo ""
echo -e "${BLUE}Goode Environment:${NC}"
goode info

echo ""
echo -e "${GREEN}All checks passed!${NC}"
echo ""
echo "Next steps:"
echo "  1. Initialize secrets: goode init-secrets"
echo "  2. Edit ~/.config/goode/secrets.yaml with your API keys"
echo "  3. Create a session: goode create my-session --workspace ."
echo "  4. Start the session: goode start my-session"
