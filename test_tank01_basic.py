#!/usr/bin/env python3
"""
Basic Tank01 API connectivity test
"""

import requests
import os
from dotenv import load_dotenv

load_dotenv("/app/backend/.env")

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY", "")
FANTASY_HOST = "tank01-fantasy-stats.p.rapidapi.com"

def test_basic_connectivity():
    """Test basic connectivity to Tank01 API"""
    print(f"🔍 Testing Tank01 API Basic Connectivity")
    print(f"Host: {FANTASY_HOST}")
    print(f"API Key: {RAPIDAPI_KEY[:10]}..." if RAPIDAPI_KEY else "No API Key")
    print("=" * 50)
    
    if not RAPIDAPI_KEY:
        print("❌ RAPIDAPI_KEY not found in environment")
        return
    
    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": FANTASY_HOST,
        "Accept": "application/json",
    }
    
    # Test 1: Try to access the base URL
    try:
        url = f"https://{FANTASY_HOST}/"
        response = requests.get(url, headers=headers, timeout=10)
        print(f"Base URL test: Status {response.status_code}")
        print(f"Response: {response.text[:200]}...")
    except Exception as e:
        print(f"Base URL test failed: {str(e)}")
    
    print()
    
    # Test 2: Try a simple endpoint that might exist
    simple_endpoints = ["", "health", "status", "info", "endpoints"]
    
    for endpoint in simple_endpoints:
        try:
            url = f"https://{FANTASY_HOST}/{endpoint}"
            response = requests.get(url, headers=headers, timeout=10)
            print(f"Testing /{endpoint}: Status {response.status_code}")
            if response.status_code != 404:
                print(f"  Response: {response.text[:100]}...")
        except Exception as e:
            print(f"Testing /{endpoint}: Error - {str(e)}")
    
    print()
    
    # Test 3: Check if we get authentication errors vs endpoint not found
    try:
        # Try with wrong API key
        wrong_headers = {
            "X-RapidAPI-Key": "wrong_key",
            "X-RapidAPI-Host": FANTASY_HOST,
            "Accept": "application/json",
        }
        url = f"https://{FANTASY_HOST}/getNFLTeams"
        response = requests.get(url, headers=wrong_headers, timeout=10)
        print(f"Wrong API key test: Status {response.status_code}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Wrong API key test failed: {str(e)}")

if __name__ == "__main__":
    test_basic_connectivity()