# OAuth Authentication Setup Guide

This guide explains how to configure OAuth authentication for Google and Microsoft providers in the ARTH game.

## Overview

OAuth authentication allows users to sign in using their Google or Microsoft accounts instead of creating a separate username and password. OAuth accounts are automatically linked to existing accounts if the email addresses match.

## Prerequisites

- Backend server running
- Frontend server running
- Access to Google Cloud Console (for Google OAuth)
- Access to Microsoft Azure Portal (for Microsoft OAuth)

## Google OAuth Setup

### Step 1: Create OAuth 2.0 Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the **Google+ API**:
   - Navigate to "APIs & Services" > "Library"
   - Search for "Google+ API"
   - Click "Enable"

### Step 2: Configure OAuth Consent Screen

1. Go to "APIs & Services" > "OAuth consent screen"
2. Choose "External" user type (unless you have a Google Workspace)
3. Fill in the required information:
   - App name: "ARTH"
   - User support email: Your email
   - Developer contact information: Your email
4. Add scopes:
   - `openid`
   - `email`
   - `profile`
5. Add test users (for development) if needed
6. Save and continue

### Step 3: Create OAuth 2.0 Client ID

1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "OAuth 2.0 Client ID"
3. Choose "Web application" as the application type
4. Configure:
   - Name: "ARTH Web Client"
   - Authorized redirect URIs:
     - Development: `http://localhost:5173/auth/callback/google`
     - Production: `https://yourdomain.com/auth/callback/google`
5. Click "Create"
6. Copy the **Client ID** and **Client Secret**

### Step 4: Add Credentials to Backend

Add to `backend/.env`:

```env
GOOGLE_CLIENT_ID=your-google-client-id-here
GOOGLE_CLIENT_SECRET=your-google-client-secret-here
```

## Microsoft OAuth Setup

### Step 1: Register Application in Azure

1. Go to [Azure Portal](https://portal.azure.com/)
2. Navigate to "Azure Active Directory" > "App registrations"
3. Click "New registration"
4. Configure:
   - Name: "ARTH"
   - Supported account types: "Accounts in any organizational directory and personal Microsoft accounts"
   - Redirect URI:
     - Platform: Web
     - URI: `http://localhost:5173/auth/callback/microsoft` (development)
     - Or: `https://yourdomain.com/auth/callback/microsoft` (production)
5. Click "Register"

### Step 2: Configure API Permissions

1. In your app registration, go to "API permissions"
2. Click "Add a permission"
3. Select "Microsoft Graph" > "Delegated permissions"
4. Add permissions:
   - `openid`
   - `email`
   - `profile`
   - `User.Read`
5. Click "Add permissions"
6. Click "Grant admin consent" (if you have admin access)

### Step 3: Create Client Secret

1. Go to "Certificates & secrets"
2. Click "New client secret"
3. Add description: "ARTH OAuth Secret"
4. Set expiration (recommended: 24 months)
5. Click "Add"
6. **Copy the secret value immediately** (it won't be shown again)

### Step 4: Get Application (Client) ID

1. In your app registration overview, copy the **Application (client) ID**

### Step 5: Add Credentials to Backend

Add to `backend/.env`:

```env
MICROSOFT_CLIENT_ID=your-microsoft-client-id-here
MICROSOFT_CLIENT_SECRET=your-microsoft-client-secret-here
```

## Environment Configuration

Complete `backend/.env` file:

```env
# OAuth Settings
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
MICROSOFT_CLIENT_ID=your-microsoft-client-id
MICROSOFT_CLIENT_SECRET=your-microsoft-client-secret
FRONTEND_URL=http://localhost:5173
```

For production, update `FRONTEND_URL` to your production domain.

## Database Migration

Run the migration to add OAuth fields to the users table:

```bash
cd backend
alembic upgrade head
```

This will:
- Add `oauth_provider`, `oauth_id`, and `oauth_email` columns
- Make `password_hash` nullable (for OAuth users)
- Create indexes for OAuth lookups

## Testing OAuth Flow

### Manual Testing

1. Start the backend server:
   ```bash
   cd backend
   python -m uvicorn app.main:app --reload --port 8000
   ```

2. Start the frontend server:
   ```bash
   cd frontend
   npm run dev
   ```

3. Navigate to `http://localhost:5173/login`
4. Click "Continue with Google" or "Continue with Microsoft"
5. Complete the OAuth flow:
   - You'll be redirected to the provider's login page
   - Sign in with your account
   - Authorize the application
   - You'll be redirected back to the app and logged in

### Automated Testing

Run the OAuth tests:

```bash
# Backend unit tests
cd backend
pytest tests/unit/test_oauth_service.py -v

# Backend integration tests
pytest tests/integration/test_oauth_flow.py -v
```

## OAuth Flow Details

1. **User clicks OAuth button** → Frontend redirects to `/api/v1/auth/oauth/{provider}`
2. **Backend redirects to provider** → User sees provider's login/consent screen
3. **User authorizes** → Provider redirects to `/api/v1/auth/oauth/{provider}/callback?code=...`
4. **Backend exchanges code for token** → Gets access token from provider
5. **Backend fetches user info** → Gets email, name, etc. from provider
6. **Backend finds/creates user**:
   - If OAuth account exists → Authenticate
   - If email exists → Link OAuth to existing account
   - Otherwise → Create new account
7. **Backend generates JWT** → Creates session token
8. **Backend redirects to frontend** → `/auth/callback?token=...`
9. **Frontend processes token** → Sets user in auth store
10. **User redirected to menu** → Logged in and ready to play

## Account Linking

OAuth accounts are automatically linked to existing accounts when:
- The OAuth provider email matches an existing user's email
- The existing account doesn't already have an OAuth provider linked

This allows users to:
- Sign up with email/password, then later link Google/Microsoft
- Sign up with OAuth, then later add a password
- Use either method to sign in

## Security Considerations

- OAuth tokens are exchanged server-side only
- Client secrets are never exposed to the frontend
- JWT tokens are used for session management
- OAuth state parameter can be added for CSRF protection (future enhancement)
- Rate limiting should be applied to OAuth endpoints (future enhancement)

## Troubleshooting

### "OAuth not configured" error
- Check that client ID and secret are set in `.env`
- Restart the backend server after updating `.env`

### Redirect URI mismatch
- Ensure redirect URIs in provider console match exactly
- Check `FRONTEND_URL` in backend `.env`
- Include protocol (http/https) and port if needed

### "Invalid client" error
- Verify client ID and secret are correct
- Check that the OAuth app is enabled in provider console
- For Google: Ensure OAuth consent screen is published (or add test users)

### Account linking not working
- Check that emails match exactly (case-sensitive in some providers)
- Verify database migration ran successfully
- Check logs for errors during account linking

## Production Deployment

1. Update redirect URIs in both Google and Microsoft consoles to production URLs
2. Update `FRONTEND_URL` in production `.env` to production domain
3. Use HTTPS for all OAuth redirects
4. Consider adding OAuth state parameter validation
5. Implement rate limiting on OAuth endpoints
6. Monitor OAuth authentication logs

## Support

For issues or questions:
- Check backend logs for OAuth errors
- Verify provider console settings
- Test with provider's OAuth playground/tools
- Review OAuth service code in `backend/app/services/oauth_service.py`

