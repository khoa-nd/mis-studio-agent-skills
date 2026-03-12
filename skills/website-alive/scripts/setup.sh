#!/bin/bash
#
# Setup script for website-alive skill
# Installs Python dependencies and Playwright browser
#

set -e

echo "=== Website Alive Skill Setup ==="
echo

# Check Python 3
echo "[1/4] Checking Python 3..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed."
    echo "Please install Python 3:"
    echo "  - macOS: brew install python3"
    echo "  - Ubuntu: sudo apt install python3 python3-pip"
    echo "  - Windows: Download from https://www.python.org/downloads/"
    exit 1
fi
PYTHON_VERSION=$(python3 --version 2>&1)
echo "  Found: $PYTHON_VERSION"

# Check pip
echo "[2/4] Checking pip..."
if ! python3 -m pip --version &> /dev/null; then
    echo "ERROR: pip is not available."
    echo "Please install pip:"
    echo "  - macOS/Linux: python3 -m ensurepip --upgrade"
    echo "  - Or: curl https://bootstrap.pypa.io/get-pip.py | python3"
    exit 1
fi
echo "  Found: $(python3 -m pip --version)"

# Install Playwright
echo "[3/4] Installing Playwright..."
python3 -m pip install --quiet --upgrade playwright
echo "  Playwright installed."

# Install Chromium browser
echo "[4/4] Installing Chromium browser for Playwright..."
python3 -m playwright install chromium
echo "  Chromium installed."

echo
echo "=== Setup Complete ==="
echo
echo "You can now run health checks with:"
echo "  python3 scripts/check_alive.py https://example.com"
echo
