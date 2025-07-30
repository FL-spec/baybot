#!/bin/bash
set -e

echo "Starting Railway deployment..."

# Wait for DATABASE_URL to be available
if [ -n "$DATABASE_URL" ]; then
    echo "PostgreSQL DATABASE_URL detected"
else
    echo "No DATABASE_URL found, using SQLite fallback"
fi

# Start the application
exec python3 railway_deploy.py
