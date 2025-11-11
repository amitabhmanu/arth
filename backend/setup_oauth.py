#!/usr/bin/env python3
"""
OAuth Setup Helper Script

This script helps you configure OAuth for Google and Microsoft providers.
It will guide you through the process and update your .env file.
"""

import os
import sys
from pathlib import Path

def read_env_file():
    """Read current .env file"""
    env_path = Path('.env')
    if not env_path.exists():
        print("❌ .env file not found!")
        return None
    
    env_vars = {}
    with open(env_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                env_vars[key.strip()] = value.strip()
    return env_vars

def write_env_file(env_vars):
    """Write updated .env file"""
    env_path = Path('.env')
    
    # Read existing file to preserve comments
    lines = []
    if env_path.exists():
        with open(env_path, 'r') as f:
            lines = f.readlines()
    
    # Update OAuth values
    updated_lines = []
    oauth_keys = ['GOOGLE_CLIENT_ID', 'GOOGLE_CLIENT_SECRET', 
                  'MICROSOFT_CLIENT_ID', 'MICROSOFT_CLIENT_SECRET', 'FRONTEND_URL']
    
    for line in lines:
        updated = False
        for key in oauth_keys:
            if line.startswith(f'{key}='):
                updated_lines.append(f'{key}={env_vars.get(key, "")}\n')
                updated = True
                break
        if not updated:
            updated_lines.append(line)
    
    # Add missing keys
    existing_keys = {line.split('=')[0] for line in updated_lines if '=' in line}
    for key in oauth_keys:
        if key not in existing_keys:
            updated_lines.append(f'{key}={env_vars.get(key, "")}\n')
    
    with open(env_path, 'w') as f:
        f.writelines(updated_lines)

def main():
    print("=" * 60)
    print("OAuth Setup Helper for ARTH")
    print("=" * 60)
    print()
    
    env_vars = read_env_file()
    if env_vars is None:
        sys.exit(1)
    
    print("This script will help you configure OAuth credentials.")
    print("You can configure Google, Microsoft, or both.")
    print()
    
    # Check current status
    has_google = bool(env_vars.get('GOOGLE_CLIENT_ID'))
    has_microsoft = bool(env_vars.get('MICROSOFT_CLIENT_ID'))
    
    if has_google:
        print("✅ Google OAuth is configured")
    else:
        print("❌ Google OAuth is not configured")
    
    if has_microsoft:
        print("✅ Microsoft OAuth is configured")
    else:
        print("❌ Microsoft OAuth is not configured")
    
    print()
    print("To set up OAuth, you need to:")
    print("1. Create OAuth applications in Google Cloud Console and/or Microsoft Azure")
    print("2. Get client IDs and secrets")
    print("3. Add them to your .env file")
    print()
    print("📖 Detailed instructions: docs/oauth_setup.md")
    print()
    
    # Ask if user wants to configure now
    response = input("Do you want to configure OAuth credentials now? (y/n): ").strip().lower()
    
    if response != 'y':
        print("\nYou can manually edit the .env file or run this script again later.")
        print("\nQuick setup guide:")
        print("1. Google: https://console.cloud.google.com/apis/credentials")
        print("2. Microsoft: https://portal.azure.com/#blade/Microsoft_AAD_RegisteredApps/ApplicationsListBlade")
        print("3. Add credentials to backend/.env file")
        print("4. Restart the backend server")
        return
    
    # Configure Google
    if not has_google:
        print("\n" + "=" * 60)
        print("Google OAuth Setup")
        print("=" * 60)
        print("\n1. Go to: https://console.cloud.google.com/apis/credentials")
        print("2. Create a new OAuth 2.0 Client ID")
        print("3. Set authorized redirect URI: http://localhost:5173/auth/callback/google")
        print("4. Copy the Client ID and Client Secret")
        print()
        
        google_id = input("Enter Google Client ID (or press Enter to skip): ").strip()
        if google_id:
            google_secret = input("Enter Google Client Secret: ").strip()
            env_vars['GOOGLE_CLIENT_ID'] = google_id
            env_vars['GOOGLE_CLIENT_SECRET'] = google_secret
            print("✅ Google OAuth configured!")
    
    # Configure Microsoft
    if not has_microsoft:
        print("\n" + "=" * 60)
        print("Microsoft OAuth Setup")
        print("=" * 60)
        print("\n1. Go to: https://portal.azure.com/#blade/Microsoft_AAD_RegisteredApps/ApplicationsListBlade")
        print("2. Register a new application")
        print("3. Set redirect URI: http://localhost:5173/auth/callback/microsoft")
        print("4. Create a client secret")
        print("5. Copy the Application (Client) ID and Client Secret")
        print()
        
        ms_id = input("Enter Microsoft Client ID (or press Enter to skip): ").strip()
        if ms_id:
            ms_secret = input("Enter Microsoft Client Secret: ").strip()
            env_vars['MICROSOFT_CLIENT_ID'] = ms_id
            env_vars['MICROSOFT_CLIENT_SECRET'] = ms_secret
            print("✅ Microsoft OAuth configured!")
    
    # Set frontend URL if not set
    if not env_vars.get('FRONTEND_URL'):
        env_vars['FRONTEND_URL'] = 'http://localhost:5173'
    
    # Write updated .env
    write_env_file(env_vars)
    print("\n✅ .env file updated!")
    print("\n⚠️  Don't forget to restart your backend server for changes to take effect.")
    print("   Run: python -m uvicorn app.main:app --reload")

if __name__ == '__main__':
    main()

