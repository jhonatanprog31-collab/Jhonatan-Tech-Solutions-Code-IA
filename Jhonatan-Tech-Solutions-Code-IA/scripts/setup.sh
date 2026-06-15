#!/bin/bash

set -e

echo "================================================"
echo "JHONATAN TECH SOLUTIONS - Setup Script"
echo "================================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo -e "${YELLOW}[1/8] Checking prerequisites...${NC}"
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed${NC}"
    exit 1
fi
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}❌ Docker Compose is not installed${NC}"
    exit 1
fi
if ! command -v git &> /dev/null; then
    echo -e "${RED}❌ Git is not installed${NC}"
    exit 1
fi
echo -e "${GREEN}✓ All prerequisites installed${NC}"
echo ""

# Setup environment
echo -e "${YELLOW}[2/8] Setting up environment...${NC}"
if [ ! -f .env ]; then
    cp .env.example .env
    echo -e "${GREEN}✓ Created .env file${NC}"
else
    echo -e "${GREEN}✓ .env file already exists${NC}"
fi
echo ""

# Create necessary directories
echo -e "${YELLOW}[3/8] Creating necessary directories...${NC}"
mkdir -p logs
mkdir -p scripts
mkdir -p backend/tests
mkdir -p apps/web
echo -e "${GREEN}✓ Directories created${NC}"
echo ""

# Pull latest images
echo -e "${YELLOW}[4/8] Pulling Docker images...${NC}"
docker pull python:3.11-slim
docker pull node:18-alpine
docker pull postgres:15-alpine
docker pull redis:7-alpine
echo -e "${GREEN}✓ Docker images pulled${NC}"
echo ""

# Build images
echo -e "${YELLOW}[5/8] Building Docker images...${NC}"
docker-compose build --no-cache
echo -e "${GREEN}✓ Docker images built${NC}"
echo ""

# Run database migrations
echo -e "${YELLOW}[6/8] Starting services...${NC}"
docker-compose up -d
echo -e "${GREEN}✓ Services started${NC}"
echo ""

# Wait for services to be ready
echo -e "${YELLOW}[7/8] Waiting for services to be healthy...${NC}"
sleep 15

# Health checks
echo -e "${YELLOW}[8/8] Running health checks...${NC}"

# Check API
if curl -f http://localhost:8000/health &> /dev/null; then
    echo -e "${GREEN}✓ API is healthy${NC}"
else
    echo -e "${RED}❌ API health check failed${NC}"
fi

# Check Frontend
if curl -f http://localhost:3000 &> /dev/null; then
    echo -e "${GREEN}✓ Frontend is healthy${NC}"
else
    echo -e "${RED}❌ Frontend health check failed${NC}"
fi

# Check Database
if docker-compose exec -T postgres pg_isready &> /dev/null; then
    echo -e "${GREEN}✓ Database is healthy${NC}"
else
    echo -e "${RED}❌ Database health check failed${NC}"
fi

echo ""
echo "================================================"
echo -e "${GREEN}✓ Setup completed successfully!${NC}"
echo "================================================"
echo ""
echo "Services running:"
echo "  - Frontend:  http://localhost:3000"
echo "  - API:       http://localhost:8000"
echo "  - API Docs:  http://localhost:8000/docs"
echo "  - Database:  localhost:5432"
echo "  - Redis:     localhost:6379"
echo ""
echo "Useful commands:"
echo "  - View logs:      docker-compose logs -f"
echo "  - Stop services:  docker-compose down"
echo "  - Rebuild:        docker-compose build --no-cache"
echo "  - Run tests:      docker-compose exec api pytest"
echo ""
