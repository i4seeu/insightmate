#!/bin/bash

echo "🚀 Setting up InsightMate..."

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

# Check if Node.js is available
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is required but not installed."
    exit 1
fi

# Check if Redis is available
if ! command -v redis-server &> /dev/null; then
    echo "⚠️  Redis is not installed. Please install Redis for caching."
    echo "   On macOS: brew install redis"
    echo "   On Ubuntu: sudo apt-get install redis-server"
fi

echo "📦 Installing dependencies..."

# Install root dependencies
npm install

# Install frontend dependencies
cd frontend
npm install
cd ..

# Install backend dependencies
cd backend
pip install -r requirements.txt
cd ..

echo "✅ Dependencies installed successfully!"

echo "🔧 Setting up environment..."

# Create .env file if it doesn't exist
if [ ! -f backend/.env ]; then
    cp backend/env.example backend/.env
    echo "📝 Created backend/.env from template"
    echo "⚠️  Please edit backend/.env and set your configuration"
fi

# Create storage directories
mkdir -p backend/storage/docs
mkdir -p backend/storage/chroma

echo "🎉 Setup complete!"
echo ""
echo "To start the application:"
echo "  npm run dev"
echo ""
echo "To start Redis (if installed):"
echo "  redis-server"
echo ""
echo "Don't forget to:"
echo "  1. Set OPENAI_API_KEY in backend/.env for AI features"
echo "  2. Configure your database connections"
echo "  3. Start Redis server"
