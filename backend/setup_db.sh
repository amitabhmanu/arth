#!/bin/bash
# Database setup script for ARTH

echo "Setting up ARTH database..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "Creating .env file from .env.example..."
    cp .env.example .env
    echo "Please edit .env and add your OpenAI API key and other settings"
fi

# Check if PostgreSQL is running
echo "Checking PostgreSQL connection..."
python -c "
from app.config import settings
import psycopg2
try:
    conn = psycopg2.connect(settings.database_url.replace('postgresql+asyncpg://', 'postgresql://'))
    print('✓ PostgreSQL is accessible')
    conn.close()
except Exception as e:
    print(f'✗ Cannot connect to PostgreSQL: {e}')
    print('Please start PostgreSQL or run: docker-compose up -d db')
    exit(1)
" || exit 1

# Run migrations
echo "Running database migrations..."
alembic upgrade head

echo "✓ Database setup complete!"

