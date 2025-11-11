#!/usr/bin/env python3
"""Test OpenAI API key validity"""
import sys
import os
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API key from environment or command line argument
API_KEY = sys.argv[1] if len(sys.argv) > 1 else os.getenv("OPENAI_API_KEY", "")

if not API_KEY:
    print("Error: OpenAI API key not provided")
    print("Usage: python test_openai_key.py <api_key>")
    print("Or set OPENAI_API_KEY in .env file")
    sys.exit(1)

print("Testing OpenAI API key...")
print("=" * 50)

try:
    client = OpenAI(api_key=API_KEY)
    
    # Make a simple API call to test the key
    print("Making test API call...")
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "user", "content": "Say 'API key is valid' if you can read this."}
        ],
        max_tokens=10
    )
    
    message = response.choices[0].message.content
    print(f"✓ API Key is VALID!")
    print(f"Response: {message}")
    print(f"Model used: {response.model}")
    print(f"Tokens used: {response.usage.total_tokens}")
    
    # Also test if we can access the account info
    print("\nChecking account status...")
    # Note: OpenAI Python SDK doesn't have a direct account info endpoint
    # But a successful API call means the key is valid
    
    print("\n" + "=" * 50)
    print("✓ API Key validation successful!")
    print("\nYou can add this key to your .env file:")
    print(f"OPENAI_API_KEY={API_KEY}")
    
except Exception as e:
    error_msg = str(e)
    print(f"✗ API Key validation FAILED")
    print(f"Error: {error_msg}")
    
    if "Invalid API key" in error_msg or "Incorrect API key" in error_msg:
        print("\nThe API key appears to be invalid or incorrect.")
    elif "rate limit" in error_msg.lower():
        print("\nThe API key is valid but you've hit a rate limit.")
    elif "insufficient_quota" in error_msg.lower() or "quota" in error_msg.lower():
        print("\nThe API key is valid but has no remaining quota.")
    else:
        print("\nUnable to verify the API key. Please check:")
        print("  - The key is correct and complete")
        print("  - You have internet connectivity")
        print("  - OpenAI services are accessible")
    
    sys.exit(1)

