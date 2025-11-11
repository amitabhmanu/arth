# ARTH - A Philosophical Life Simulation Game

A philosophical life simulation game built with React (TypeScript + Vite) and FastAPI, where players engage in meaningful dialogues with AI-powered mentors to explore different philosophical traditions.

## Project Structure

```
arth/
├── backend/          # FastAPI backend
│   ├── app/         # Application code
│   ├── data/        # Mentor data and narrative content
│   └── alembic/     # Database migrations
├── frontend/         # React + TypeScript frontend
│   └── src/
│       ├── core/    # Core game logic
│       ├── services/# API services
│       ├── store/   # State management (Zustand)
│       └── ui/      # UI components and screens
├── docs/            # Documentation
└── docker-compose.yml
```

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+ (or use Docker Compose)
- OpenAI API key

## Quick Start

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create and activate virtual environment:**
   
   **Windows (PowerShell):**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
   
   **Linux/Mac:**
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up database:**
   - Create PostgreSQL database named `arth`
   - Create user `arth` with password `arth`
   - Or use the setup script: `python setup_database_simple.py`

5. **Run database migrations:**
   ```bash
   python -m alembic upgrade head
   ```

6. **Set up environment variables:**
   - Create `.env` file in `backend/` directory
   - Add your OpenAI API key:
     ```
     OPENAI_API_KEY=your-openai-api-key-here
     DATABASE_URL=postgresql://arth:arth@localhost:5432/arth
     CORS_ORIGINS=http://localhost:3000,http://localhost:5173
     ```

7. **Start the backend server:**
   
   **Windows (PowerShell):**
   ```powershell
   cd backend
   uvicorn app.main:app --reload
   ```
   
   **Linux/Mac:**
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

   The backend will run on `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Set up environment variables (optional):**
   - Create `.env` file in `frontend/` directory
   - Set API URL (defaults to `http://localhost:8000`):
     ```
     VITE_API_URL=http://localhost:8000
     ```

4. **Start the development server:**
   ```bash
   npm run dev
   ```

   The frontend will run on `http://localhost:5173`

## Features

### Phase 1 (Completed)
- ✅ User authentication (register/login with JWT)
- ✅ OAuth integration (Google, Microsoft)
- ✅ Game session management
- ✅ Dialogue system with AI-powered mentors
- ✅ LLM integration (OpenAI GPT-4)
- ✅ Save/load game state
- ✅ Responsive UI with Tailwind CSS
- ✅ Error handling and validation

### Phase 2 (Completed)
- ✅ **Multiple Mentors** - Interact with 3 mentors:
  - **Marcus** - The Stoic Elder (Stoicism)
  - **Kenji** - The Zen Master (Buddhism)
  - **Sage** - The Existential Guide (Existentialism)
- ✅ **Relationship System** - Track understanding, trust, and impact with each mentor
- ✅ **Relationship Progression** - Four relationship levels (1-4) that unlock deeper dialogue
- ✅ **Philosophical Profile** - Track alignment with different philosophical traditions
- ✅ **Choice Impact** - Choices affect relationships and philosophical alignment
- ✅ **Cross-Mentor References** - Mentors reference conversations with other mentors at higher relationship levels
- ✅ **Mentor Selection UI** - Easy switching between mentors
- ✅ **Relationship Visualization** - View relationship progress with each mentor
- ✅ **Profile Tracking** - See your philosophical alignment evolve

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login user
- `GET /api/v1/auth/oauth/google` - Google OAuth redirect
- `GET /api/v1/auth/oauth/google/callback` - Google OAuth callback
- `GET /api/v1/auth/oauth/microsoft` - Microsoft OAuth redirect
- `GET /api/v1/auth/oauth/microsoft/callback` - Microsoft OAuth callback

### Sessions
- `GET /api/v1/sessions` - List user sessions
- `POST /api/v1/sessions` - Create new session
- `GET /api/v1/sessions/{id}` - Get session
- `PUT /api/v1/sessions/{id}` - Update session
- `DELETE /api/v1/sessions/{id}` - Delete session

### Dialogue
- `POST /api/v1/dialogue/start` - Start dialogue with a mentor
- `POST /api/v1/dialogue/respond` - Send player response
- `POST /api/v1/dialogue/more-options` - Get more dialogue options
- `GET /api/v1/dialogue/{session_id}/history` - Get dialogue history

### Relationships
- `GET /api/v1/relationships/{session_id}` - Get all relationships for a session
- `GET /api/v1/relationships/{session_id}/{mentor_id}` - Get relationship with specific mentor
- `POST /api/v1/relationships/{session_id}/update` - Update relationship

### Profile
- `GET /api/v1/profile/{session_id}` - Get philosophical profile (auto-creates if missing)
- `POST /api/v1/profile/{session_id}/analyze-choice` - Analyze choice impact on profile

### Mentors
- `GET /api/v1/mentors` - List available mentors
- `GET /api/v1/mentors/{mentor_id}` - Get mentor details

## Running Tests

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

### E2E Tests
```bash
cd frontend
npx playwright test
```

## Development Notes

### TypeScript Configuration
The project uses `verbatimModuleSyntax: true` which requires:
- Type-only imports: `import type { ... }` for types/interfaces
- Explicit re-exports: `export type { ... }` instead of `export type *`

### CORS Configuration
The backend is configured to allow requests from:
- `http://localhost:3000`
- `http://localhost:5173`

CORS headers are automatically added to all responses, including error responses.

### Database Migrations
Current migrations:
- `001_initial_migration` - Users, sessions, dialogue logs
- `002_add_oauth_fields` - OAuth support
- `003_add_relationships_and_profile` - Relationships and philosophical profiles

Always run migrations after pulling updates:
```bash
cd backend
python -m alembic upgrade head
```

## Troubleshooting

### Backend Issues

**Database connection errors:**
- Verify PostgreSQL is running
- Check `DATABASE_URL` in `.env` matches your database credentials
- Ensure database `arth` and user `arth` exist

**CORS errors:**
- Verify `CORS_ORIGINS` in `.env` includes your frontend URL
- Check that backend is running and accessible

**Import errors:**
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

### Frontend Issues

**Module import errors:**
- Clear Vite cache: `rm -rf node_modules/.vite` (or `Remove-Item -Recurse node_modules\.vite` on PowerShell)
- Restart dev server
- Check that all type imports use `import type`

**Type errors:**
- Run `npm run build` to check for TypeScript errors
- Ensure all type-only imports use `import type`

### Common Issues

**"Profile not found" error:**
- Profiles are now auto-created when accessed - this should be resolved

**"Mentors not showing":**
- Verify mentor JSON files exist in `backend/data/mentors/`
- Check backend logs for path resolution errors

**"Wrong mentor displayed":**
- Clear browser cache and refresh
- Ensure session is reloaded after selecting a mentor

## License

MIT
