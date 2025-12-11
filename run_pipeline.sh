#!/bin/bash

# Automated RAG Pipeline Script
# Simple shell script to run the complete pipeline

set -e  # Exit on error

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions
print_header() {
    echo -e "\n${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}\n"
}

print_step() {
    echo -e "${GREEN}[Step $1]${NC} $2"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

# Check if URL provided
if [ "$#" -eq 0 ]; then
    echo "Usage: ./run_pipeline.sh <website_url> [mode]"
    echo ""
    echo "Examples:"
    echo "  ./run_pipeline.sh https://www.shreecement.com"
    echo "  ./run_pipeline.sh https://www.shreecement.com mcp"
    echo ""
    echo "Modes:"
    echo "  interactive - Terminal chatbot (default)"
    echo "  mcp        - MCP server for Claude Desktop"
    exit 1
fi

URL=$1
MODE=${2:-interactive}

print_header "AUTOMATED RAG PIPELINE"
echo "URL: $URL"
echo "Mode: $MODE"

# Activate virtual environment
print_step 0 "Activating virtual environment..."
source prod/bin/activate
print_success "Virtual environment activated"

# Step 1: Scraping
print_step 1 "Scraping website..."
echo "$URL" | python3 Scrapper.py

if [ -f "website_scrape.csv" ]; then
    ROWS=$(wc -l < website_scrape.csv)
    print_success "Scraped $ROWS pages"
else
    print_error "Scraping failed - CSV not created"
    exit 1
fi

# Step 2: Generate embeddings
print_step 2 "Generating embeddings..."
python3 DataBase.py

if [ $? -eq 0 ]; then
    print_success "Embeddings generated successfully"
else
    print_error "Embedding generation failed"
    exit 1
fi

# Step 3: Start chatbot
print_step 3 "Starting chatbot..."

if [ "$MODE" = "mcp" ]; then
    print_header "MCP SERVER RUNNING"
    echo "Connect from Claude Desktop"
    echo "Press Ctrl+C to stop"
    python3 mcp_server.py
else
    print_header "CHATBOT READY"
    echo "Type your questions or 'exit' to quit"
    python3 main.py
fi
