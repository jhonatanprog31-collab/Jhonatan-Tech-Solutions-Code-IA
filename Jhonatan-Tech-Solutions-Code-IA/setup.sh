#!/bin/bash

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions
print_header() {
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}================================${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

# Main
print_header "Jhonatan Tech Solutions IA - Setup Script"

# Check prerequisites
print_info "Checking prerequisites..."

command -v docker >/dev/null 2>&1 || { print_error "Docker is not installed"; exit 1; }
print_success "Docker installed"

command -v docker-compose >/dev/null 2>&1 || { print_error "Docker Compose is not installed"; exit 1; }
print_success "Docker Compose installed"

command -v git >/dev/null 2>&1 || { print_error "Git is not installed"; exit 1; }
print_success "Git installed"

# Create .env if not exists
if [ ! -f .env ]; then
    print_info "Creating .env file..."
    cp .env.example .env
    print_success ".env file created"
else
    print_success ".env file exists"
fi

# Build Docker images
print_header "Building Docker images"
docker-compose build
if [ $? -eq 0 ]; then
    print_success "Docker images built successfully"
else
    print_error "Failed to build Docker images"
    exit 1
fi

# Start services
print_header "Starting services"
docker-compose up -d
if [ $? -eq 0 ]; then
    print_success "Services started"
else
    print_error "Failed to start services"
    exit 1
fi

# Wait for services
print_info "Waiting for services to be ready..."
sleep 10

# Check health
print_info "Checking API health..."
health_response=$(curl -s http://localhost:8000/health)
if echo "$health_response" | grep -q "healthy"; then
    print_success "API is healthy"
else
    print_error "API health check failed"
    print_info "Checking logs..."
    docker-compose logs api | tail -20
fi

# Print access information
print_header "✨ Setup Complete!"
echo ""
echo -e "${GREEN}Access your application:${NC}"
echo -e "  Frontend:     ${BLUE}http://localhost:3000${NC}"
echo -e "  API:          ${BLUE}http://localhost:8000${NC}"
echo -e "  API Docs:     ${BLUE}http://localhost:8000/docs${NC}"
echo -e "  ReDoc:        ${BLUE}http://localhost:8000/redoc${NC}"
echo ""
echo -e "${GREEN}Useful commands:${NC}"
echo -e "  View logs:    ${YELLOW}docker-compose logs -f${NC}"
echo -e "  Stop:         ${YELLOW}docker-compose down${NC}"
echo -e "  Restart:      ${YELLOW}docker-compose restart${NC}"
echo ""
echo -e "${GREEN}Documentation:${NC}"
echo -e "  README:       ${BLUE}./README.md${NC}"
echo -e "  Quick Start:  ${BLUE}./QUICK_START.md${NC}"
echo -e "  Developer:    ${BLUE}./DEVELOPER_GUIDE.md${NC}"
echo ""
print_success "Ready to code! 🚀"
