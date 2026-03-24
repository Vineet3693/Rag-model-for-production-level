#!/bin/bash
# Enterprise RAG System - Initial Setup Script

set -e

echo "=========================================="
echo "Enterprise RAG System - Setup Script"
echo "=========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo -e "\n${YELLOW}Checking Python version...${NC}"
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Create virtual environment
echo -e "\n${YELLOW}Creating virtual environment...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

# Activate virtual environment
echo -e "\n${YELLOW}Activating virtual environment...${NC}"
source venv/bin/activate

# Install backend dependencies
echo -e "\n${YELLOW}Installing backend dependencies...${NC}"
cd backend
pip install --upgrade pip
pip install -r requirements.txt
cd ..
echo -e "${GREEN}✓ Backend dependencies installed${NC}"

# Install frontend dependencies
echo -e "\n${YELLOW}Installing frontend dependencies...${NC}"
cd frontend
npm install
cd ..
echo -e "${GREEN}✓ Frontend dependencies installed${NC}"

# Create .env file from example
echo -e "\n${YELLOW}Setting up environment variables...${NC}"
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "${YELLOW}! Please update .env with your API keys${NC}"
else
    echo -e "${GREEN}✓ .env file already exists${NC}"
fi

# Initialize Firebase (if Firebase CLI is installed)
if command -v firebase &> /dev/null; then
    echo -e "\n${YELLOW}Initializing Firebase...${NC}"
    cd firebase/functions
    npm install
    cd ../..
    echo -e "${GREEN}✓ Firebase functions dependencies installed${NC}"
else
    echo -e "\n${YELLOW}! Firebase CLI not found. Install with: npm install -g firebase-tools${NC}"
fi

# Create necessary directories
echo -e "\n${YELLOW}Creating necessary directories...${NC}"
mkdir -p logs data/temp uploads

# Set permissions
echo -e "\n${YELLOW}Setting permissions...${NC}"
chmod +x scripts/*.sh
chmod +x scripts/*.py

echo -e "\n${GREEN}=========================================="
echo "Setup Complete!"
echo "==========================================${NC}"
echo -e "\n${YELLOW}Next steps:${NC}"
echo "1. Update .env file with your API keys"
echo "2. Configure Firebase project"
echo "3. Set up Pinecone index"
echo "4. Run: docker-compose up -d"
echo "5. Access the app at http://localhost:3000"
echo ""
