#!/usr/bin/env python3
"""Verify OpenAI API key is set correctly in .env"""
import sys
from app.config import settings

# This script just verifies that a key is set, not a specific key
expected_key = None  # No specific key to check against

print("Verifying OpenAI API key in configuration...")
print("=" * 50)

if settings.openai_api_key:
    print("✓ OpenAI API key is set in config")
    print(f"Key starts with: {settings.openai_api_key[:20]}...")
    print(f"Key ends with: ...{settings.openai_api_key[-10:]}")
    print("\n✓ Configuration is ready!")
else:
    print("⚠ OpenAI API key is not set")
    print("Please set OPENAI_API_KEY in your .env file")
    sys.exit(1)

