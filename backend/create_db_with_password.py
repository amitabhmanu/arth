#!/usr/bin/env python3
"""Create database with password kulshrestha"""
import psycopg2

# Connect as postgres user
admin_conn = psycopg2.connect('postgresql://postgres:kulshrestha@localhost:5432/postgres')
admin_conn.autocommit = True
cur = admin_conn.cursor()

# Check if database exists
cur.execute("SELECT 1 FROM pg_database WHERE datname = 'arth'")
exists = cur.fetchone()

if not exists:
    print("Creating database 'arth'...")
    cur.execute('CREATE DATABASE arth')
    print("✓ Database 'arth' created")
else:
    print("✓ Database 'arth' already exists")

# Check if user exists
cur.execute("SELECT 1 FROM pg_user WHERE usename = 'arth'")
user_exists = cur.fetchone()

if not user_exists:
    print("Creating user 'arth'...")
    cur.execute("CREATE USER arth WITH PASSWORD 'kulshrestha'")
    print("✓ User 'arth' created")
else:
    print("✓ User 'arth' already exists")
    # Update password
    print("Updating password for user 'arth'...")
    cur.execute("ALTER USER arth WITH PASSWORD 'kulshrestha'")
    print("✓ Password updated")

# Grant privileges
cur.execute('GRANT ALL PRIVILEGES ON DATABASE arth TO arth')
print("✓ Privileges granted")

cur.close()
admin_conn.close()

# Test connection with new credentials
print("\nTesting connection with new credentials...")
test_conn = psycopg2.connect('postgresql://arth:kulshrestha@localhost:5432/arth')
test_cur = test_conn.cursor()
test_cur.execute('SELECT version()')
print("✓ Connected successfully!")
print("PostgreSQL version:", test_cur.fetchone()[0][:70])
test_cur.close()
test_conn.close()

print("\n✓ Database setup complete!")

