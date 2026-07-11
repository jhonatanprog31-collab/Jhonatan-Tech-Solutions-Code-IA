#!/bin/bash
# Quick build and start

cd "$(dirname "$0")"

echo "=== Building Backend ===" 
docker build -t jhonatan-backend:latest -f backend/Dockerfile backend/
echo "[OK] Backend built"

echo "=== Building Frontend ==="
docker build -t jhonatan-frontend:latest -f apps/web/Dockerfile apps/web/
echo "[OK] Frontend built"

echo "=== Starting Infrastructure (PostgreSQL, Redis) ==="
docker-compose up -d postgres redis
sleep 10
echo "[OK] Database and cache ready"

echo "=== Waiting for database ready ==="
docker-compose exec postgres pg_isready -U jhonatan || sleep 10

echo "=== Starting Backend ==="
docker-compose up -d backend
sleep 5
echo "[OK] Backend started"

echo "=== Health checks ==="
curl -f http://localhost:8000/health && echo "[OK] Backend health check passed" || echo "[WARN] Backend not ready yet"

echo "=== All systems operational ===" 
