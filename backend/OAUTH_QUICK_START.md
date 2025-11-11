# OAuth Quick Start Guide

This guide will help you quickly set up OAuth authentication for Google and/or Microsoft.

## Prerequisites

- Backend server running
- Frontend server running
- Access to Google Cloud Console (for Google) and/or Microsoft Azure Portal (for Microsoft)

## Quick Setup (5 minutes)

### Option 1: Use the Setup Script

```bash
cd backend
python setup_oauth.py
```

The script will guide you through the process interactively.

### Option 2: Manual Setup

#### Step 1: Google OAuth Setup

1. **Go to Google Cloud Console**
   - Visit: https://console.cloud.google.com/
   - Create a new project or select an existing one

2. **Enable OAuth Consent Screen**
   - Navigate to: APIs & Services > OAuth consent screen
   - Choose "External" user type
   - Fill in:
     - App name: `ARTH`
     - User support email: Your email
     - Developer contact: Your email
   - Add scopes: `openid`, `email`, `profile`
   - Save

3. **Create OAuth 2.0 Credentials**
   - Go to: APIs & Services > Credentials
   - Click "Create Credentials" > "OAuth 2.0 Client ID"
   - Application type: Web application
   - Name: `ARTH Web Client`
   - Authorized redirect URIs: `http://localhost:5173/auth/callback/google`
   - Click "Create"
   - **Copy the Client ID and Client Secret**

4. **Add to .env file**
   ```env
   GOOGLE_CLIENT_ID=your-client-id-here
   GOOGLE_CLIENT_SECRET=your-client-secret-here
   ```

#### Step 2: Microsoft OAuth Setup

1. **Go to Azure Portal**
   - Visit: https://portal.azure.com/
   - Navigate to: Azure Active Directory > App registrations

2. **Register New Application**
   - Click "New registration"
   - Name: `ARTH`
   - Supported account types: "Accounts in any organizational directory and personal Microsoft accounts"
   - Redirect URI:
     - Platform: Web
     - URI: `http://localhost:5173/auth/callback/microsoft`
   - Click "Register"

3. **Configure API Permissions**
   - Go to: API permissions
   - Click "Add a permission" > "Microsoft Graph" > "Delegated permissions"
   - Add: `openid`, `email`, `profile`, `User.Read`
   - Click "Add permissions"

4. **Create Client Secret**
   - Go to: Certificates & secrets
   - Click "New client secret"
   - Description: `ARTH OAuth Secret`
   - Expiration: 24 months (recommended)
   - Click "Add"
   - **Copy the secret value immediately** (it won't be shown again)

5. **Get Application (Client) ID**
   - In the Overview page, copy the **Application (client) ID**

6. **Add to .env file**
   ```env
   MICROSOFT_CLIENT_ID=your-client-id-here
   MICROSOFT_CLIENT_SECRET=your-client-secret-here
   ```

#### Step 3: Update .env File

Edit `backend/.env` and add:

```env
# OAuth Configuration
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
MICROSOFT_CLIENT_ID=your-microsoft-client-id
MICROSOFT_CLIENT_SECRET=your-microsoft-client-secret
FRONTEND_URL=http://localhost:5173
```

#### Step 4: Run Database Migration

Make sure the OAuth database fields are added:

```bash
cd backend
alembic upgrade head
```

#### Step 5: Restart Backend Server

The backend server needs to be restarted to load the new environment variables:

```bash
# Stop the current server (Ctrl+C)
# Then restart:
python -m uvicorn app.main:app --reload
```

## Testing OAuth

1. Start both servers (backend and frontend)
2. Navigate to: http://localhost:5173/login
3. Click "Continue with Google" or "Continue with Microsoft"
4. Complete the OAuth flow
5. You should be redirected back and logged in

## Troubleshooting

### "OAuth not configured" error
- Check that client IDs and secrets are set in `.env`
- Restart the backend server after updating `.env`

### Redirect URI mismatch
- Ensure redirect URIs in provider console match exactly:
  - Google: `http://localhost:5173/auth/callback/google`
  - Microsoft: `http://localhost:5173/auth/callback/microsoft`
- Check `FRONTEND_URL` in `.env` matches your frontend URL

### "Invalid client" error
- Verify client ID and secret are correct
- Check that OAuth app is enabled in provider console
- For Google: Ensure OAuth consent screen is published (or add test users)

## Need More Help?

- Detailed guide: `docs/oauth_setup.md`
- OAuth service code: `backend/app/services/oauth_service.py`
- API endpoints: `backend/app/api/v1/auth.py`

