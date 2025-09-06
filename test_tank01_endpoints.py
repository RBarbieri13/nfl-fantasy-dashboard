#!/usr/bin/env python3
"""
Test various Tank01 endpoint names to find the correct ones
"""

import requests
import os
from dotenv import load_dotenv

load_dotenv("/app/backend/.env")

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY", "")
FANTASY_HOST = "tank01-fantasy-stats.p.rapidapi.com"
FANTASY_BASE = f"https://{FANTASY_HOST}"

def test_endpoint(endpoint_name, params=None):
    """Test a Tank01 endpoint directly"""
    if not RAPIDAPI_KEY:
        print("❌ RAPIDAPI_KEY not configured")
        return None
        
    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": FANTASY_HOST,
        "Accept": "application/json",
    }
    
    url = f"{FANTASY_BASE}/{endpoint_name}"
    
    try:
        response = requests.get(url, headers=headers, params=params or {}, timeout=10)
        print(f"Testing {endpoint_name}: Status {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"  ✅ SUCCESS - Response keys: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
            return data
        else:
            print(f"  ❌ FAILED - {response.text}")
            return None
            
    except Exception as e:
        print(f"  ❌ ERROR - {str(e)}")
        return None

def main():
    print("🔍 Testing Tank01 API Endpoint Names")
    print("=" * 50)
    
    # Test the actual documented endpoints
    endpoints_to_test = [
        "getNFLTeams",
        "getNFLTeamRoster", 
        "getNFLBettingOdds"
    ]
    
    print("Testing documented endpoints:")
    for endpoint in endpoints_to_test:
        if endpoint == "getNFLTeamRoster":
            test_endpoint(endpoint, {"teamAbv": "ATL"})
        elif endpoint == "getNFLBettingOdds":
            test_endpoint(endpoint, {"gameDate": "20240905"})
        else:
            test_endpoint(endpoint, {})
        print()
    
    print("\nTesting other possible player stats endpoints:")
    # Test various possible endpoint names for player stats
    player_endpoints = [
        "getNFLPlayerWeeklyStats",
        "getNFLPlayerStats", 
        "getNFLSnapCounts",
        "getNFLDkSalaries",
        "getNFLDkProjections",
        "getNFLGames",
        "getNFLSchedule",
        "getNFLPlayerGameStats",
        "getNFLWeeklyStats",
        "getPlayerStats",
        "getSnapCounts",
        "getDkSalaries",
        "getDkProjections",
        "getNFLBoxScore",
        "getNFLGameStats",
        "getNFLPlayerInfo"
    ]
    
    params = {"season": 2024, "week": 1}
    
    for endpoint in endpoints_to_test:
        test_endpoint(endpoint, params)
        print()

if __name__ == "__main__":
    main()