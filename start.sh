#!/bin/bash
# Startup script for Distributed Job Execution Platform

echo "=========================================="
echo "  Distributed Job Execution Platform"
echo "=========================================="
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running"
    echo "Please start Docker Desktop and try again"
    exit 1
fi

echo "✓ Docker is running"
echo ""

# Build and start services
echo "🚀 Building and starting services..."
echo ""
docker-compose up -d --build

if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "  ✅ Platform started successfully!"
    echo "=========================================="
    echo ""
    echo "Services:"
    echo "  - API:              http://localhost:8000"
    echo "  - API Docs:         http://localhost:8000/docs"
    echo "  - Health Check:     http://localhost:8000/health"
    echo "  - PgAdmin:          http://localhost:5050"
    echo "  - Redis Commander:  http://localhost:8081"
    echo ""
    echo "To view logs:"
    echo "  docker-compose logs -f"
    echo ""
    echo "To stop:"
    echo "  docker-compose down"
    echo ""
    echo "To test:"
    echo "  python test_client.py example_jobs/hello_world.py"
    echo ""
else
    echo ""
    echo "❌ Error starting services"
    echo "Check logs with: docker-compose logs"
    exit 1
fi


