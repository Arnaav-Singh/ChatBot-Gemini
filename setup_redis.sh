#!/bin/bash

# Redis Setup Script for RAG Chatbot
# This script installs and configures Redis for the caching system

echo "🚀 Redis Setup for RAG Chatbot"
echo "================================"
echo ""

# Detect OS
if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
else
    echo "❌ Unsupported OS: $OSTYPE"
    exit 1
fi

echo "📍 Detected OS: $OS"
echo ""

# Install Redis
echo "📦 Installing Redis..."
if [ "$OS" == "macos" ]; then
    if ! command -v brew &> /dev/null; then
        echo "❌ Homebrew not found. Please install Homebrew first:"
        echo "   /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
        exit 1
    fi
    
    brew install redis
    echo "✅ Redis installed via Homebrew"
    
elif [ "$OS" == "linux" ]; then
    sudo apt-get update
    sudo apt-get install -y redis-server
    echo "✅ Redis installed via apt"
fi

echo ""

# Start Redis
echo "🔄 Starting Redis..."
if [ "$OS" == "macos" ]; then
    brew services start redis
    echo "✅ Redis started as a service"
elif [ "$OS" == "linux" ]; then
    sudo systemctl start redis
    sudo systemctl enable redis
    echo "✅ Redis started and enabled"
fi

echo ""

# Test Redis connection
echo "🧪 Testing Redis connection..."
sleep 2
if redis-cli ping > /dev/null 2>&1; then
    echo "✅ Redis is running and responding to PING"
else
    echo "❌ Redis is not responding. Please check the installation."
    exit 1
fi

echo ""

# Install Python Redis package
echo "📦 Installing Python Redis package..."
if [ -d "prod" ]; then
    source prod/bin/activate
    pip install redis>=5.0.0
    echo "✅ Python Redis package installed in virtual environment"
else
    echo "⚠️  Virtual environment 'prod' not found"
    echo "   Installing globally..."
    pip3 install redis>=5.0.0
    echo "✅ Python Redis package installed globally"
fi

echo ""

# Display Redis info
echo "📊 Redis Information:"
echo "--------------------"
redis-cli INFO server | grep "redis_version"
redis-cli INFO server | grep "os"
redis-cli INFO memory | grep "used_memory_human"

echo ""

# Test cache manager
echo "🧪 Testing cache manager..."
if [ -f "cache_manager.py" ]; then
    python3 << EOF
from cache_manager import CacheManager
cache = CacheManager()
if cache.enabled:
    print("✅ Cache manager initialized successfully")
    stats = cache.get_cache_stats()
    print(f"   Total keys: {stats.get('total_keys', 0)}")
else:
    print("❌ Cache manager failed to initialize")
EOF
else
    echo "⚠️  cache_manager.py not found in current directory"
fi

echo ""
echo "✅ Redis setup complete!"
echo ""
echo "📝 Next steps:"
echo "   1. Run the chatbot: python3 main.py"
echo "   2. Check cache stats: Type 'cache stats' in the chatbot"
echo "   3. Clear cache: Type 'cache clear' in the chatbot"
echo ""
echo "📖 For more information, see REDIS_CACHING.md"
