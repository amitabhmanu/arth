-- SQL script to create ARTH database and user
-- Run this with: psql -U postgres -f create_database.sql

-- Create database
CREATE DATABASE arth;

-- Create user (if not exists)
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_user WHERE usename = 'arth') THEN
        CREATE USER arth WITH PASSWORD 'arth';
    END IF;
END
$$;

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE arth TO arth;

-- Connect to arth database and set ownership
\c arth
ALTER DATABASE arth OWNER TO arth;

