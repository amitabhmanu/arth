@echo off
REM Database setup script for ARTH (Windows)

echo Setting up ARTH database...

REM Check if .env file exists
if not exist .env (
    echo Creating .env file from .env.example...
    copy .env.example .env
    echo Please edit .env and add your OpenAI API key and other settings
)

REM Run migrations
echo Running database migrations...
python -m alembic upgrade head

echo Database setup complete!

