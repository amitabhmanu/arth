# Quick Database Setup Guide

## Step 1: Create Database and User

You have two options:

### Option A: Using psql (if you have PostgreSQL client installed)

```bash
psql -U postgres
```

Then run:
```sql
CREATE DATABASE arth;
CREATE USER arth WITH PASSWORD 'arth';
GRANT ALL PRIVILEGES ON DATABASE arth TO arth;
\q
```

### Option B: Using SQL file

If you know your PostgreSQL admin password, you can run:

```bash
psql -U postgres -f create_database.sql
```

Or on Windows with password prompt:
```bash
psql -U postgres -W -f create_database.sql
```

### Option C: Using pgAdmin or another GUI tool

1. Connect to your PostgreSQL server
2. Create a new database named `arth`
3. Create a new user named `arth` with password `arth`
4. Grant all privileges on database `arth` to user `arth`

## Step 2: Run Migrations

Once the database is created, run:

```bash
cd backend
python -m alembic upgrade head
```

## Step 3: Verify Setup

Test the connection:

```bash
python -c "from app.database.session import engine; print('Database connected!')"
```

Or check tables:

```bash
psql -U arth -d arth -c "\dt"
```

You should see:
- users
- game_sessions  
- dialogue_logs
- alembic_version

## Troubleshooting

**If you get "password authentication failed":**
- Check your PostgreSQL password
- You may need to use: `psql -U postgres -h localhost`
- Or update the DATABASE_URL in `.env` with correct credentials

**If you get "database does not exist":**
- Make sure you created the database in Step 1
- Check the database name matches in `.env`

**If migrations fail:**
- Ensure the database user has CREATE TABLE permissions
- Check that you're connected to the correct database

