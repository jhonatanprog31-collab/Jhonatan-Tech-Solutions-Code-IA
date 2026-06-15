# Production Deployment Guide

## Overview

This guide provides comprehensive instructions for deploying JHONATAN TECH SOLUTIONS CODE AI to production environments.

## Prerequisites

- Docker & Docker Compose
- Ubuntu 20.04+ or CentOS 8+ (Linux Server)
- SSL/TLS Certificate (recommended)
- Domain name
- 4GB+ RAM, 20GB+ disk space
- Git

## Pre-Deployment Checklist

- [ ] Environment variables configured
- [ ] SSL certificates prepared
- [ ] Database backups enabled
- [ ] Monitoring tools installed
- [ ] Firewall rules configured
- [ ] DNS configured
- [ ] Load balancer setup (if applicable)

## Deployment Steps

### 1. Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Install Git
sudo apt install git -y

# Create deploy user
sudo useradd -m -s /bin/bash deploy
sudo usermod -aG docker deploy
```

### 2. Application Deployment

```bash
# Clone repository
cd /opt
sudo git clone https://github.com/yourusername/jhonatan-code-ai.git
sudo chown -R deploy:deploy jhonatan-code-ai
cd jhonatan-code-ai

# Switch to deploy user
sudo su - deploy
cd /opt/jhonatan-code-ai

# Setup environment for production
cp .env.example .env
nano .env  # Edit with production values

# Update critical values:
# - DEBUG=False
# - ENVIRONMENT=production
# - SECRET_KEY (generate strong key)
# - ALLOWED_ORIGINS
# - DATABASE_URL
# - REDIS_URL

# Pull and build images
docker-compose pull
docker-compose build --no-cache

# Start services
docker-compose up -d

# Verify health
docker-compose ps
curl http://localhost:8000/health
```

### 3. Nginx Reverse Proxy Setup

```bash
# Install Nginx
sudo apt install nginx -y

# Create configuration
sudo nano /etc/nginx/sites-available/jhonatan

# Add:
upstream backend {
    server 127.0.0.1:8000;
}

upstream frontend {
    server 127.0.0.1:3000;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    ssl_certificate /etc/ssl/certs/yourdomain.crt;
    ssl_certificate_key /etc/ssl/private/yourdomain.key;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;

    # Gzip compression
    gzip on;
    gzip_types text/plain text/css text/js text/xml text/javascript application/javascript application/xml+rss;

    # API routes
    location /api/ {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        proxy_read_timeout 60s;
        proxy_connect_timeout 60s;
    }

    # API docs
    location /docs {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
    }

    # Health check endpoint
    location /health {
        proxy_pass http://backend;
    }

    # Frontend
    location / {
        proxy_pass http://frontend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
    }
}

# Enable site
sudo ln -s /etc/nginx/sites-available/jhonatan /etc/nginx/sites-enabled/

# Test nginx
sudo nginx -t

# Restart nginx
sudo systemctl restart nginx
```

### 4. SSL Certificate Setup (Let's Encrypt)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Generate certificate
sudo certbot certonly --standalone -d yourdomain.com -d www.yourdomain.com

# Auto-renewal
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
```

### 5. Database Backup & Monitoring

```bash
# Create backup directory
mkdir -p /opt/jhonatan-code-ai/backups

# Setup automated backups (cron)
sudo crontab -e

# Add this line (daily backup at 2 AM):
0 2 * * * cd /opt/jhonatan-code-ai && docker-compose exec -T postgres pg_dump -U postgres jhonatan_db | gzip > backups/db_backup_$(date +\%Y\%m\%d).sql.gz

# Keep only last 30 days
0 3 * * * find /opt/jhonatan-code-ai/backups -name "*.gz" -mtime +30 -delete
```

### 6. Logging & Monitoring

```bash
# View logs
docker-compose logs -f api
docker-compose logs -f web
docker-compose logs -f postgres

# Install monitoring (optional)
# For Prometheus + Grafana:
docker pull prom/prometheus
docker pull grafana/grafana

# Or use cloud providers:
# - AWS CloudWatch
# - Google Cloud Monitoring
# - Datadog
```

### 7. Firewall Configuration

```bash
# Enable UFW
sudo ufw enable

# Allow SSH
sudo ufw allow 22/tcp

# Allow HTTP/HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Deny all other
sudo ufw default deny incoming
sudo ufw default allow outgoing

# Verify rules
sudo ufw status
```

## Post-Deployment Verification

```bash
# Check all services running
docker-compose ps

# Test API endpoints
curl -I https://yourdomain.com/api/status
curl -I https://yourdomain.com/health

# Check SSL certificate
openssl s_client -connect yourdomain.com:443

# Monitor logs
docker-compose logs --tail=100 -f
```

## Scaling & Load Balancing

### Multi-Server Deployment

```bash
# Use Docker Swarm or Kubernetes for multiple servers

# Docker Swarm
docker swarm init
docker stack deploy -c docker-compose.yml jhonatan

# Kubernetes
kubectl apply -f k8s/deployment.yaml
```

### Load Balancer Configuration

- Use AWS ALB, Google Cloud Load Balancer, or HAProxy
- Configure health checks on `/health`
- Set appropriate timeouts (60s recommended)

## Performance Optimization

### Database
- Enable connection pooling
- Create indexes on frequently queried columns
- Regular VACUUM operations
- Monitor slow queries

### Caching
- Configure Redis for session storage
- Implement API response caching
- Use browser caching headers

### Frontend
- Enable gzip compression
- Minify CSS/JS
- Use CDN for static assets
- Optimize images

## Security Hardening

- [ ] SSL/TLS enabled
- [ ] Firewall configured
- [ ] Regular security updates
- [ ] Strong database passwords
- [ ] Redis password enabled
- [ ] API rate limiting enabled
- [ ] CORS properly configured
- [ ] Security headers set
- [ ] WAF rules configured (if using cloud)

## Rollback Procedures

```bash
# If deployment fails, rollback:

# 1. Stop current containers
docker-compose down

# 2. Restore database backup
docker-compose exec postgres psql -U postgres < backups/db_backup_latest.sql.gz

# 3. Checkout previous version
git checkout v1.0.0

# 4. Rebuild and restart
docker-compose build
docker-compose up -d
```

## Monitoring Checklist

- [ ] CPU usage < 80%
- [ ] Memory usage < 85%
- [ ] Disk usage < 90%
- [ ] API response time < 200ms
- [ ] Database connections healthy
- [ ] Redis cache hit rate > 80%
- [ ] Error rate < 1%

## Support & Maintenance

For issues or questions:
1. Check logs: `docker-compose logs -f`
2. Review documentation
3. Contact support team
4. Create GitHub issue

## Version Updates

```bash
# Check for updates
git fetch origin

# Update to latest version
git pull origin main
docker-compose pull
docker-compose up -d
```

---

**Last Updated:** 2024
**Maintained by:** JHONATAN TECH SOLUTIONS
