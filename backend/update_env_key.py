#!/usr/bin/env python3
"""Update OpenAI API key in .env file"""
import re
import sys

if len(sys.argv) < 2:
    print("Error: API key not provided")
    print("Usage: python update_env_key.py <api_key>")
    sys.exit(1)

new_key = sys.argv[1]

print("Updating .env file with new OpenAI API key...")

# Read current .env
with open('.env', 'r') as f:
    content = f.read()

# Replace OPENAI_API_KEY line
pattern = r'^OPENAI_API_KEY=.*$'
replacement = f'OPENAI_API_KEY={new_key}'

new_content = re.sub(pattern, replacement, content, flags=re.MULTILINE)

# If no OPENAI_API_KEY line exists, add it
if 'OPENAI_API_KEY=' not in new_content:
    if new_content.endswith('\n'):
        new_content += f'OPENAI_API_KEY={new_key}\n'
    else:
        new_content += f'\nOPENAI_API_KEY={new_key}\n'

# Write back
with open('.env', 'w') as f:
    f.write(new_content)

print("✓ .env file updated")
print(f"Key ends with: ...{new_key[-10:]}")

# Verify
from app.config import settings
if settings.openai_api_key == new_key:
    print("✓ Configuration verified - key is correctly set!")
else:
    print("⚠ Warning: Key mismatch after update")
    print("You may need to restart your application for changes to take effect")

