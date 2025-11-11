#!/usr/bin/env python3
"""
Simple database setup - assumes database and user already exist or uses defaults
"""
import psycopg2
import sys
import os
from pathlib import Path

# Default connection from config
DEFAULT_DB_URL = "postgresql://arth:arth@localhost:5432/arth"
ADMIN_DB_URL = "postgresql://postgres@localhost:5432/postgres"  # Try peer auth

def check_database_exists():
    """Check if we can connect to the arth database"""
    try:
        conn = psycopg2.connect(DEFAULT_DB_URL)
        conn.close()
        return True
    except:
        return False

def create_database_simple():
    """Try to create database using peer authentication or existing connection"""
    # Try to connect to postgres database first
    try:
        # Try peer authentication (no password, uses Windows user)
        conn = psycopg2.connect("postgresql://localhost:5432/postgres")
        conn.autocommit = True
        cur = conn.cursor()
        
        # Check if database exists
        cur.execute("SELECT 1 FROM pg_database WHERE datname = 'arth'")
        if not cur.fetchone():
            print("Creating database 'arth'...")
            cur.execute("CREATE DATABASE arth")
            print("✓ Database 'arth' created")
        else:
            print("✓ Database 'arth' already exists")
        
        # Check if user exists
        cur.execute("SELECT 1 FROM pg_user WHERE usename = 'arth'")
        if not cur.fetchone():
            print("Creating user 'arth'...")
            cur.execute("CREATE USER arth WITH PASSWORD 'arth'")
            print("✓ User 'arth' created")
        else:
            print("✓ User 'arth' already exists")
        
        # Grant privileges
        cur.execute("GRANT ALL PRIVILEGES ON DATABASE arth TO arth")
        print("✓ Privileges granted")
        
        cur.close()
        conn.close()
        return True
    except psycopg2.OperationalError as e:
        print(f"⚠ Could not create database automatically: {e}")
        print("\nPlease create the database manually:")
        print("  psql -U postgres")
        print("  CREATE DATABASE arth;")
        print("  CREATE USER arth WITH PASSWORD 'arth';")
        print("  GRANT ALL PRIVILEGES ON DATABASE arth TO arth;")
        print("  \\q")
        return False

def main():
    print("ARTH Database Setup")
    print("=" * 50)
    
    # Check if database already exists and is accessible
    if check_database_exists():
        print("✓ Database 'arth' is accessible")
    else:
        print("Database 'arth' not accessible, attempting to create...")
        if not create_database_simple():
            print("\n⚠ Please create the database manually and run this script again")
            print("Or ensure PostgreSQL is configured with peer authentication")
            sys.exit(1)
    
    # Create .env file if it doesn't exist
    env_file = Path(".env")
    if not env_file.exists():
        print("\nCreating .env file...")
        env_content = """# Database
DATABASE_URL=postgresql://arth:arth@localhost:5432/arth

# OpenAI API
OPENAI_API_KEY=your-openai-api-key-here

# JWT
JWT_SECRET_KEY=dev-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Environment
ENVIRONMENT=development
"""
        env_file.write_text(env_content)
        print("✓ .env file created")
        print("⚠ Please edit .env and add your OPENAI_API_KEY!")
    else:
        print("✓ .env file already exists")
    
    # Run migrations
    print("\nRunning database migrations...")
    result = os.system("python -m alembic upgrade head")
    
    if result == 0:
        print("\n" + "=" * 50)
        print("✓ Database setup complete!")
        print("\nNext steps:")
        print("1. Edit backend/.env and add your OPENAI_API_KEY")
        print("2. Start the backend: uvicorn app.main:app --reload")
    else:
        print("\n⚠ Migration failed. Please check the error above.")
        sys.exit(1)

if __name__ == "__main__":
    main()

