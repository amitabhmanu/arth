#!/usr/bin/env python3
"""Grant schema permissions to arth user"""
import psycopg2

# Connect as postgres user
admin_conn = psycopg2.connect('postgresql://postgres:kulshrestha@localhost:5432/arth')
admin_conn.autocommit = True
cur = admin_conn.cursor()

# Grant schema permissions
print("Granting schema permissions...")
cur.execute("GRANT ALL ON SCHEMA public TO arth")
cur.execute("ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO arth")
cur.execute("ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO arth")
print("✓ Schema permissions granted")

# Make user owner of public schema (if possible)
try:
    cur.execute("ALTER SCHEMA public OWNER TO arth")
    print("✓ Made user owner of public schema")
except:
    print("⚠ Could not change schema owner (may already be set)")

cur.close()
admin_conn.close()
print("✓ Permissions setup complete!")

