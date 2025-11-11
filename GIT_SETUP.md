# Git Setup Guide

This guide will help you initialize and prepare the ARTH project for version control.

## Initial Setup

### 1. Initialize Git Repository

```bash
cd /c/Users/Amitabh/projects/arth
git init
```

### 2. Create Environment Files

Before committing, make sure you have `.env.example` files (these are ignored by git):

**Backend `.env.example`:**
```bash
cd backend
cat > .env.example << 'EOF'
# Database Configuration
DATABASE_URL=postgresql://arth:arth@localhost:5432/arth
TEST_DATABASE_URL=

# Redis Configuration (optional)
REDIS_URL=

# OpenAI API Key (required)
OPENAI_API_KEY=your-openai-api-key-here

# JWT Configuration
JWT_SECRET_KEY=dev-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# CORS Configuration
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# OAuth Configuration (optional)
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
MICROSOFT_CLIENT_ID=
MICROSOFT_CLIENT_SECRET=
FRONTEND_URL=http://localhost:5173

# Environment
ENVIRONMENT=development
EOF
```

**Frontend `.env.example`:**
```bash
cd ../frontend
cat > .env.example << 'EOF'
# API Configuration
VITE_API_URL=http://localhost:8000
EOF
```

### 3. Verify .gitignore

The root `.gitignore` file is already configured to ignore:
- Virtual environments (`venv/`, `.venv/`)
- Node modules (`node_modules/`)
- Environment files (`.env`, `.env.local`, etc.)
- Build outputs (`dist/`, `build/`)
- Test results and coverage reports
- IDE files (`.vscode/`, `.idea/`)
- Python cache files (`__pycache__/`, `*.pyc`)
- OS files (`.DS_Store`, `Thumbs.db`)

### 4. Check What Will Be Committed

```bash
cd /c/Users/Amitabh/projects/arth
git status
```

Review the files that will be committed. Make sure no sensitive information is included.

### 5. Add Files to Git

```bash
# Add all files (respecting .gitignore)
git add .

# Review what will be committed
git status
```

### 6. Create Initial Commit

```bash
git commit -m "Initial commit: ARTH Phase 1 & 2 implementation

- User authentication with JWT and OAuth
- Game session management
- Dialogue system with AI-powered mentors
- Multiple mentors (Marcus, Kenji, Sage)
- Relationship tracking and progression
- Philosophical profile system
- Choice impact analysis
- Full-stack TypeScript/React frontend
- FastAPI backend with PostgreSQL
- Comprehensive test suite"
```

## Remote Repository Setup

### 1. Create Repository on GitHub/GitLab

1. Go to GitHub/GitLab and create a new repository
2. **Do NOT** initialize with README, .gitignore, or license (we already have these)

### 2. Add Remote and Push

```bash
# Add remote (replace with your repository URL)
git remote add origin https://github.com/yourusername/arth.git

# Or for SSH:
# git remote add origin git@github.com:yourusername/arth.git

# Push to remote
git branch -M main
git push -u origin main
```

## Important Notes

### Before Pushing

1. **Never commit `.env` files** - They contain sensitive API keys
2. **Never commit actual credentials** - Use `.env.example` as a template
3. **Review `backend/app/config.py`** - Make sure no hardcoded secrets
4. **Check for test files** - Test screenshots and debug images are ignored
5. **Verify database URLs** - No production database URLs in code

### Files That Should NOT Be Committed

- Any `.env` file
- `venv/` or `.venv/` directories
- `node_modules/` directory
- `__pycache__/` directories
- `*.pyc` files
- Test results and coverage reports
- IDE configuration files (unless team-shared)

### Recommended .gitignore Additions (if needed)

If you have project-specific files to ignore, add them to the root `.gitignore`:

```gitignore
# Project-specific
backend/data/cache/
frontend/.next/
*.local
```

## Verification Checklist

Before your first push, verify:

- [ ] `.env` files are not tracked (check with `git status`)
- [ ] Virtual environment is not tracked
- [ ] `node_modules/` is not tracked
- [ ] No API keys or secrets in code
- [ ] `.env.example` files exist (optional but recommended)
- [ ] README.md is up to date
- [ ] All sensitive data is excluded

## Common Commands

```bash
# Check what files are tracked
git ls-files

# Check what files are ignored
git status --ignored

# Remove accidentally committed file
git rm --cached <file>
git commit -m "Remove sensitive file"

# Update .gitignore and apply
git rm -r --cached .
git add .
git commit -m "Update .gitignore"
```

