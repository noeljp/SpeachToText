#!/bin/bash

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "🚀 Starting SpeechToText API..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  No .env file found. Creating from .env.example...${NC}"
    if [ -f .env.example ]; then
        cp .env.example .env
        echo -e "${YELLOW}⚠️  Please edit .env file and set your API_TOKEN before continuing!${NC}"
        exit 1
    else
        echo -e "${RED}❌ .env.example not found!${NC}"
        exit 1
    fi
fi

# Check if config file exists
if [ ! -f config/config.yaml ]; then
    echo -e "${YELLOW}⚠️  No config.yaml found. Creating from example...${NC}"
    if [ -f config/config.yaml.example ]; then
        cp config/config.yaml.example config/config.yaml
        echo -e "${GREEN}✅ Created config/config.yaml${NC}"
    fi
fi

# Load environment variables
export $(grep -v '^#' .env | xargs)

# Check if API_TOKEN is set
if [ -z "$API_TOKEN" ] || [ "$API_TOKEN" = "your-secret-token-here-change-this" ]; then
    echo -e "${RED}❌ Please set a valid API_TOKEN in .env file!${NC}"
    exit 1
fi

# Create necessary directories
mkdir -p logs /tmp/audio

echo -e "${GREEN}✅ Configuration validated${NC}"

# Check if running with docker-compose or standalone
if [ "$1" = "docker" ]; then
    echo "🐳 Building and starting with Docker Compose..."
    docker-compose up --build
elif [ "$1" = "local" ]; then
    echo "💻 Starting local development server..."
    
    # Check if virtual environment exists
    if [ ! -d "venv" ]; then
        echo "📦 Creating virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Install dependencies
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
    
    # Run the application
    echo -e "${GREEN}✅ Starting API on port ${PORT:-3020}...${NC}"
    python3 -m uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-3020} --reload
else
    echo "Usage: $0 [docker|local]"
    echo "  docker - Build and run with Docker Compose"
    echo "  local  - Run locally with Python virtual environment"
    exit 1
fi
