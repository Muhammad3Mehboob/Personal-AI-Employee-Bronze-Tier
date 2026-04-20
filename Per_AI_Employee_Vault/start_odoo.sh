#!/bin/bash
# Script to start Odoo service with Docker Compose

echo "Starting Odoo service with Docker Compose..."

# Navigate to the docker directory
cd docker

# Start the services
docker-compose up -d

echo "Odoo services started successfully!"
echo "Odoo should be available at http://localhost:8069"
echo ""
echo "To check the status of the services, run:"
echo "  docker-compose ps"
echo ""
echo "To view Odoo logs, run:"
echo "  docker-compose logs -f odoo-server"