# Database Setup Instructions

## Prerequisites

1. **PostgreSQL 15+** installed and running, OR
2. **Docker** installed (for using Docker Compose)

## Option 1: Using Docker Compose (Recommended)

1. **Start the database:**
   ```bash
   docker-compose up -d db
   ```

2. **Wait for database to be ready** (about 10-15 seconds)

3. **Run migrations:**
   ```bash
   cd backend
   python -m alembic upgrade head
   ```

## Option 2: Using Local PostgreSQL

1. **Create the database:**
   ```bash
   createdb arth
   # Or using psql:
   # psql -U postgres -c "CREATE DATABASE arth;"
   ```

2. **Create a user (optional, or use existing user):**
   ```bash
   psql -U postgres -c "CREATE USER arth WITH PASSWORD 'arth';"
   psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE arth TO arth;"
   ```

3. **Configure connection in `.env`:**
   ```bash
   cd backend
   cp .env.example .env
   # Edit .env and set DATABASE_URL
   ```

4. **Run migrations:**
   ```bash
   python -m alembic upgrade head
   ```

## Verify Setup

Check if tables were created:
```bash
psql -U arth -d arth -c "\dt"
```

You should see:
- users
- game_sessions
- dialogue_logs
- alembic_version

## Troubleshooting

### Connection refused
- Make sure PostgreSQL is running
- Check if port 5432 is available
- Verify DATABASE_URL in `.env` matches your setup

### Migration errors
- Make sure you're in the `backend` directory
- Check that the database exists
- Verify database user has CREATE TABLE permissions

### Docker issues
- Try: `docker-compose down` then `docker-compose up -d db`
- Check logs: `docker-compose logs db`

