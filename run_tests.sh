#!/bin/bash
# Run HackerNews API tests

set -e

echo "==================================="
echo "HackerNews API Test Suite"
echo "==================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install/upgrade dependencies
echo "Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Create reports directory
mkdir -p reports

echo ""
echo "==================================="
echo "Running Tests"
echo "==================================="
echo ""

# Run tests
pytest -v --html=reports/test_report.html --self-contained-html

echo ""
echo "==================================="
echo "Tests Complete!"
echo "==================================="
echo ""
echo "Test report available at: reports/test_report.html"

