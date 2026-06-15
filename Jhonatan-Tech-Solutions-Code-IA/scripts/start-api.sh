#!/bin/bash

# Ensure logs directory exists
mkdir -p /app/logs

# Start Gunicorn with Uvicorn workers for production
gunicorn app.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000 \
    --access-logfile /app/logs/access.log \
    --error-logfile /app/logs/error.log \
    --log-level info \
    --graceful-timeout 60 \
    --timeout 60 \
    --keep-alive 5
