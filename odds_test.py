#!/usr/bin/env python3
"""
Odds Proxy Endpoint Testing - Specific Review Request
Tests the Tank01 RapidAPI odds proxy endpoint with specific game dates
"""

import requests
import json
import sys
from datetime import datetime

# Use the production backend URL from frontend/.env
BACKEND_URL = "https://ff-simplified.preview.emergentagent.com"
API_BASE = f"{BACKEND_URL}/api"

def test_odds_endpoint():
    """Test the odds proxy endpoint as requested in review"""
    print("🏈 Testing Odds Proxy Endpoint")
    print("=" * 50)
    print(f"Backend URL: {BACKEND_URL}")
    print(f"API Base: {API_BASE}")
    print(f"Test started at: {datetime.now().isoformat()}")
    print()
    
    # Test dates to try
    test_dates = ["20240905", "20240908", "20240909"]
    
    for i, game_date in enumerate(test_dates, 1):
        print(f"{i}) Testing GET /api/odds?game_date={game_date}")
        
        try:
            url = f"{API_BASE}/odds?game_date={game_date}"
            response = requests.get(url, timeout=30)
            
            print(f"   Status Code: {response.status_code}")
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    print(f"   ✅ SUCCESS - Data returned")
                    print(f"   Response Keys: {list(data.keys())}")
                    
                    # Show key information from response
                    if "success" in data:
                        print(f"   Success: {data['success']}")
                    if "status" in data:
                        print(f"   Status: {data['status']}")
                    if "requested" in data:
                        print(f"   Requested: {data['requested']}")
                    if "data" in data:
                        data_content = data["data"]
                        if isinstance(data_content, dict):
                            print(f"   Data Keys: {list(data_content.keys())}")
                            if len(str(data_content)) < 500:
                                print(f"   Data Content: {data_content}")
                            else:
                                print(f"   Data Content: Large response ({len(str(data_content))} chars)")
                        elif isinstance(data_content, list):
                            print(f"   Data: List with {len(data_content)} items")
                            if data_content and len(str(data_content[0])) < 200:
                                print(f"   First Item: {data_content[0]}")
                        else:
                            print(f"   Data: {data_content}")
                    
                    print(f"   ✅ Game date {game_date} returned data successfully")
                    break  # Success, no need to try other dates
                    
                except json.JSONDecodeError as e:
                    print(f"   ❌ Invalid JSON response: {e}")
                    print(f"   Raw Response: {response.text[:500]}...")
                    
            else:
                print(f"   ❌ HTTP {response.status_code}")
                print(f"   Error Body: {response.text}")
                
        except requests.exceptions.Timeout:
            print(f"   ❌ Request timed out after 30s")
        except requests.exceptions.RequestException as e:
            print(f"   ❌ Request failed: {e}")
        except Exception as e:
            print(f"   ❌ Unexpected error: {e}")
            
        print()
    
    # Test health endpoint
    print("4) Testing Health Endpoint GET /api/")
    try:
        response = requests.get(f"{API_BASE}/", timeout=10)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Health check passed")
            print(f"   Response: {data}")
        else:
            print(f"   ❌ Health check failed: {response.text}")
            
    except Exception as e:
        print(f"   ❌ Health check error: {e}")
    
    print()
    
    # Test teams endpoint
    print("5) Testing Teams Endpoint GET /api/teams")
    try:
        response = requests.get(f"{API_BASE}/teams", timeout=10)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Teams endpoint working")
            if "teams" in data:
                teams = data["teams"]
                print(f"   Teams count: {len(teams)}")
                if teams:
                    print(f"   Sample team: {teams[0]}")
            else:
                print(f"   Response: {data}")
        else:
            print(f"   ❌ Teams endpoint failed: {response.text}")
            
    except Exception as e:
        print(f"   ❌ Teams endpoint error: {e}")
    
    print()
    print("=" * 50)
    print("Test completed")

if __name__ == "__main__":
    test_odds_endpoint()