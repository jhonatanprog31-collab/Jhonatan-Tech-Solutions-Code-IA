#!/bin/bash

set -e

echo "================================================"
echo "JHONATAN TECH SOLUTIONS - Test & Quality Script"
echo "================================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Run Backend Tests
echo -e "${YELLOW}[1/5] Running backend tests...${NC}"
docker-compose exec -T api pytest backend/tests --cov=app --cov-report=term-missing --cov-report=html
echo -e "${GREEN}✓ Backend tests completed${NC}"
echo ""

# Run Linting
echo -e "${YELLOW}[2/5] Running flake8 linting...${NC}"
docker-compose exec -T api flake8 app --max-line-length=127 --statistics
echo -e "${GREEN}✓ Linting completed${NC}"
echo ""

# Type Checking
echo -e "${YELLOW}[3/5] Running mypy type checking...${NC}"
docker-compose exec -T api mypy app
echo -e "${GREEN}✓ Type checking completed${NC}"
echo ""

# Security Checks
echo -e "${YELLOW}[4/5] Running security checks...${NC}"
docker-compose exec -T api bandit -r app -v
echo -e "${GREEN}✓ Security checks completed${NC}"
echo ""

# Build Frontend
echo -e "${YELLOW}[5/5] Building frontend...${NC}"
docker-compose exec -T web npm run build
echo -e "${GREEN}✓ Frontend build completed${NC}"
echo ""

echo "================================================"
echo -e "${GREEN}✓ All quality checks passed!${NC}"
echo "================================================"
echo ""
echo "Reports generated:"
echo "  - Coverage: htmlcov/index.html"
echo ""
