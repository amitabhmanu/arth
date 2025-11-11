#!/usr/bin/env python3
"""
Database setup script for ARTH
Creates the database and runs migrations
"""
import psycopg2
import sys
import os
from pathlib import Path

def try_connection(connection_string):
    """Try to connect with given connection string"""
    try:
        conn = psycopg2.connect(connection_string)
        conn.close()
        return True
    except psycopg2.OperationalError:
        return False

def create_database(admin_conn_string, db_name='arth', db_user='arth', db_password='arth'):
    """Create database and user if they don't exist"""
    try:
        conn = psycopg2.connect(admin_conn_string)
        conn.autocommit = True
        cur = conn.cursor()
        
        # Check if database exists
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
        if not cur.fetchone():
            print(f"Creating database '{db_name}'...")
            cur.execute(f'CREATE DATABASE {db_name}')
            print(f"✓ Database '{db_name}' created")
        else:
            print(f"✓ Database '{db_name}' already exists")
        
        # Check if user exists
        cur.execute("SELECT 1 FROM pg_user WHERE usename = %s", (db_user,))
        if not cur.fetchone():
            print(f"Creating user '{db_user}'...")
            cur.execute(f"CREATE USER {db_user} WITH PASSWORD '{db_password}'")
            print(f"✓ User '{db_user}' created")
        else:
            print(f"✓ User '{db_user}' already exists")
        
        # Grant privileges
        cur.execute(f"GRANT ALL PRIVILEGES ON DATABASE {db_name} TO {db_user}")
        print(f"✓ Privileges granted")
        
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"✗ Error creating database: {e}")
        return False

def main():
    print("ARTH Database Setup")
    print("=" * 50)
    
    # Try common connection strings
    common_connections = [
        "postgresql://postgres@localhost:5432/postgres",  # No password
        "postgresql://postgres:postgres@localhost:5432/postgres",
        "postgresql://localhost:5432/postgres",  # Peer auth
    ]
    
    admin_conn = None
    for conn_str in common_connections:
        print(f"Trying connection: {conn_str.split('@')[0]}@...")
        if try_connection(conn_str):
            admin_conn = conn_str
            print("✓ Connected!")
            break
    
    if not admin_conn:
        print("\n✗ Could not connect to PostgreSQL with default credentials.")
        print("\nPlease provide PostgreSQL admin connection string:")
        print("Format: postgresql://[user[:password]@]host:port/database")
        admin_conn = input("Connection string: ").strip()
        
        if not try_connection(admin_conn):
            print("✗ Connection failed. Please check your credentials.")
            sys.exit(1)
    
    # Create database and user
    print("\nSetting up database...")
    if not create_database(admin_conn):
        sys.exit(1)
    
    # Create .env file if it doesn't exist
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if not env_file.exists():
        print("\nCreating .env file...")
        if env_example.exists():
            env_file.write_text(env_example.read_text())
            print("✓ .env file created from .env.example")
        else:
            # Create basic .env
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
        print("⚠ Please edit .env and add your OpenAI API key!")
    else:
        print("✓ .env file already exists")
    
    # Run migrations
    print("\nRunning database migrations...")
    os.system("python -m alembic upgrade head")
    
    print("\n" + "=" * 50)
    print("✓ Database setup complete!")
    print("\nNext steps:")
    print("1. Edit backend/.env and add your OPENAI_API_KEY")
    print("2. Start the backend: uvicorn app.main:app --reload")

if __name__ == "__main__":
    main()

