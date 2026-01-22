#!/bin/bash

echo "==============================================="
echo "   Aruba Central Portal - Quick Start"
echo "==============================================="
echo ""

# Check if .env exists
if [ ! -f "backend/.env" ]; then
    echo "⚠ Warning: backend/.env not found"
    echo "Creating from example..."
    cp backend/.env.example backend/.env
    echo "✓ Created backend/.env"
    echo "⚠ Please edit backend/.env and configure your API credentials"
    echo ""
fi

# Start Docker Compose
echo "Starting Docker containers..."
docker-compose up -d

echo ""
echo "Waiting for services to be ready..."
sleep 10

# Initialize database
echo ""
echo "Initializing database..."
docker-compose exec -T backend python /app/../scripts/init_db.py

echo ""
echo "==============================================="
echo "   Application Started Successfully!"
echo "==============================================="
echo ""
echo "Access the application:"
echo "  • Web UI:       http://localhost"
echo "  • API Docs:     http://localhost/api/docs"
echo "  • API Redoc:    http://localhost/api/redoc"
echo ""
echo "Default credentials:"
echo "  • Username: admin"
echo "  • Password: admin123"
echo ""
echo "⚠ IMPORTANT: Change the default password immediately!"
echo ""
echo "To view logs:"
echo "  docker-compose logs -f"
echo ""
echo "To stop:"
echo "  docker-compose down"
echo ""
