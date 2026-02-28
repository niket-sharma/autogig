#!/bin/bash
# Setup script for Freelance Agent

set -e

echo "🤖 Freelance Agent - Setup"
echo "=========================================="

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.8+"
    exit 1
fi

echo "✅ Python found: $(python3 --version)"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
else
    echo "✅ Virtual environment exists"
fi

# Activate venv
source venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create directories
mkdir -p data logs config

# Create .env template
if [ ! -f ".env" ]; then
    echo "📝 Creating .env template..."
    cat > .env << EOF
# Upwork API Credentials (optional for Phase 1)
# UPWORK_API_KEY="your_key_here"
# UPWORK_API_SECRET="your_secret_here"

# Telegram (for briefings)
# Configured via OpenClaw - no keys needed here
EOF
    echo "✅ .env template created"
else
    echo "✅ .env already exists"
fi

echo ""
echo "=========================================="
echo "✅ Setup complete!"
echo "=========================================="
echo ""
echo "📚 Next steps:"
echo "  1. Activate venv:     source venv/bin/activate"
echo "  2. Run scout:         python run_scout.py"
echo "  3. Check results:     cat data/filtered-*.json | jq"
echo "  4. Read setup guide:  cat config/UPWORK_SETUP.md"
echo ""
echo "🚀 For daily automated runs, add to crontab:"
echo "   0 9 * * * cd $(pwd) && ./venv/bin/python run_scout.py"
echo ""
