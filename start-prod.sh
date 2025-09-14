#!/bin/bash

# Production startup script for AI-Powered Ticketing System

echo "🚀 Starting AI-Powered Ticketing System (Production Mode)"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ .env file not found. Please create one from .env.example"
    exit 1
fi

# Check if OPENAI_API_KEY is set
if ! grep -q "OPENAI_API_KEY=" .env || grep -q "OPENAI_API_KEY=your-openai-api-key-here" .env; then
    echo "⚠️  Warning: OPENAI_API_KEY not properly set in .env file"
    echo "   AI resolution features will not work without a valid OpenAI API key"
fi

# Build and start all services
echo "🔨 Building Docker images..."
docker-compose build

echo "🚀 Starting all services..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check service health
echo "🔍 Checking service health..."

# Check PostgreSQL
if docker-compose exec postgres pg_isready -U postgres; then
    echo "✅ PostgreSQL is healthy"
else
    echo "❌ PostgreSQL is not responding"
fi

# Check backend
if curl -f http://localhost:8001/health > /dev/null 2>&1; then
    echo "✅ Backend API is healthy"
else
    echo "❌ Backend API is not responding"
fi

# Check frontend
if curl -f http://localhost:3000 > /dev/null 2>&1; then
    echo "✅ Frontend is healthy"
else
    echo "❌ Frontend is not responding"
fi

echo ""
echo "🎉 Production deployment completed!"
echo ""
echo "📋 Access URLs:"
echo "   Application: http://localhost"
echo "   Frontend: http://localhost:3000"
echo "   Backend API: http://localhost:8001"
echo "   API Documentation: http://localhost:8001/docs"
echo ""
echo "👤 Default login credentials:"
echo "   Admin: admin / admin123"
echo "   Agent: agent1 / agent123"
echo "   User: user1 / user123"
echo ""
echo "📊 Monitor services with: docker-compose logs -f"
echo "🛑 Stop services with: docker-compose down"
echo ""
echo "⚠️  Remember to:"
echo "   - Change default passwords in production"
echo "   - Set up SSL certificates for HTTPS"
echo "   - Configure proper environment variables"
echo "   - Set up backup procedures for the database"