#!/bin/bash
# Installation script for Brand Identity Analyzer skill

echo "=================================="
echo "Brand Identity Analyzer - Setup"
echo "=================================="
echo ""

# Navigate to skill directory
cd "$(dirname "$0")"

# Install Node.js dependencies
echo "📦 Installing Node.js dependencies..."
npm install
if [ $? -ne 0 ]; then
    echo "❌ Failed to install Node.js dependencies"
    exit 1
fi
echo "✅ Node.js dependencies installed"
echo ""

# Install Playwright browsers
echo "🌐 Installing Playwright browsers..."
npx playwright install chromium
if [ $? -ne 0 ]; then
    echo "❌ Failed to install Playwright browsers"
    exit 1
fi
echo "✅ Playwright browsers installed"
echo ""

# Install Python dependencies
echo "🐍 Installing Python dependencies..."
pip3 install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "❌ Failed to install Python dependencies"
    exit 1
fi
echo "✅ Python dependencies installed"
echo ""

# Check for API key
echo "🔑 Checking for ANTHROPIC_API_KEY..."
if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo "⚠️  ANTHROPIC_API_KEY is not set!"
    echo ""
    echo "Please set your API key:"
    echo "  export ANTHROPIC_API_KEY='your-api-key-here'"
    echo ""
    echo "Or add it to your ~/.zshrc or ~/.bashrc:"
    echo "  echo 'export ANTHROPIC_API_KEY=\"your-api-key\"' >> ~/.zshrc"
    echo "  source ~/.zshrc"
    echo ""
else
    echo "✅ ANTHROPIC_API_KEY is set"
    echo ""
fi

echo "=================================="
echo "✅ Installation Complete!"
echo "=================================="
echo ""
echo "To use this skill:"
echo "1. Restart Claude Code"
echo "2. Ask Claude to analyze a brand:"
echo "   'Analyze the brand identity for https://example.com'"
echo ""
echo "Or run manually:"
echo "  node scraper.js \"https://example.com\""
echo "  python3 analyzer.py"
echo ""
