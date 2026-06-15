#!/bin/bash

set -e

echo "================================================"
echo "JHONATAN TECH SOLUTIONS - Deploy Script"
echo "================================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

ENVIRONMENT=${1:-staging}

if [ "$ENVIRONMENT" != "staging" ] && [ "$ENVIRONMENT" != "production" ]; then
    echo -e "${RED}Usage: ./deploy.sh [staging|production]${NC}"
    exit 1
fi

echo -e "${YELLOW}Deploying to ${ENVIRONMENT}...${NC}"
echo ""

# Create backup
echo -e "${YELLOW}[1/6] Creating backup...${NC}"
BACKUP_DIR="backups/$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"
docker-compose exec -T postgres pg_dump -U postgres jhonatan_db > "$BACKUP_DIR/db_backup.sql"
echo -e "${GREEN}✓ Backup created at $BACKUP_DIR${NC}"
echo ""

# Stop old containers
echo -e "${YELLOW}[2/6] Stopping old containers...${NC}"
docker-compose down --remove-orphans
echo -e "${GREEN}✓ Containers stopped${NC}"
echo ""

# Pull latest code
echo -e "${YELLOW}[3/6] Pulling latest changes...${NC}"
git pull origin main
echo -e "${GREEN}✓ Latest changes pulled${NC}"
echo ""

# Build images
echo -e "${YELLOW}[4/6] Building Docker images...${NC}"
docker-compose build --no-cache
echo -e "${GREEN}✓ Images built${NC}"
echo ""

# Start services
echo -e "${YELLOW}[5/6] Starting services...${NC}"
docker-compose up -d
sleep 20
echo -e "${GREEN}✓ Services started${NC}"
echo ""

# Health checks
echo -e "${YELLOW}[6/6] Running health checks...${NC}"
for i in {1..30}; do
    if curl -f http://localhost:8000/health &> /dev/null; then
        echo -e "${GREEN}✓ API is healthy${NC}"
        break
    fi
    if [ $i -eq 30 ]; then
        echo -e "${RED}❌ API health check failed${NC}"
        exit 1
    fi
    sleep 2
done

echo ""
echo "================================================"
echo -e "${GREEN}✓ Deployment completed successfully!${NC}"
echo "================================================"
echo ""
echo "Deployed to: ${ENVIRONMENT}"
echo "Backup location: $BACKUP_DIR"
echo "Services are running and healthy"
echo ""
