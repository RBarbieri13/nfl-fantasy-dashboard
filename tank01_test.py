#!/usr/bin/env python3
"""
Tank01 Fantasy Stats API Testing
Backend data population run for Tank01 Fantasy Stats API (no user input needed).
"""

import requests
import json
import sys
from datetime import datetime

# Use the production backend URL from frontend/.env
BACKEND_URL = "https://ff-simplified.preview.emergentagent.com"
API_BASE = f"{BACKEND_URL}/api"

def test_tank01_endpoints():
    """Test Tank01 Fantasy Stats API endpoints as requested in review"""
    print("🏈 Tank01 Fantasy Stats API Testing")
    print("=" * 60)
    print(f"Testing backend at: {API_BASE}")
    print(f"Test started at: {datetime.now().isoformat()}")
    
    results = []
    
    # 1) Call GET /api/nfl/player-week?season=2024&week=1 and show status + keys preview
    print("\n1) Testing GET /api/nfl/player-week?season=2024&week=1")
    try:
        response = requests.get(f"{API_BASE}/nfl/player-week?season=2024&week=1", timeout=30)
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ SUCCESS - Response keys: {list(data.keys())}")
            
            # Show keys preview of response.data (first element if array)
            response_data = data.get('data', [])
            if isinstance(response_data, list) and len(response_data) > 0:
                first_element = response_data[0]
                print(f"   📋 First element keys: {list(first_element.keys()) if isinstance(first_element, dict) else 'Not a dict'}")
                print(f"   📊 Total elements in data array: {len(response_data)}")
            elif isinstance(response_data, dict):
                print(f"   📋 Data object keys: {list(response_data.keys())}")
            else:
                print(f"   📋 Data type: {type(response_data)}, Value: {response_data}")
            
            results.append(("player-week", True, f"Status {response.status_code}, {len(response_data) if isinstance(response_data, list) else 'N/A'} items"))
        else:
            print(f"   ❌ FAILED - HTTP {response.status_code}")
            print(f"   Error: {response.text}")
            results.append(("player-week", False, f"HTTP {response.status_code}: {response.text}"))
            
    except Exception as e:
        print(f"   ❌ FAILED - Exception: {str(e)}")
        results.append(("player-week", False, f"Exception: {str(e)}"))
    
    # 2) Call GET /api/nfl/snap-counts?season=2024&week=1 and show status + keys preview
    print("\n2) Testing GET /api/nfl/snap-counts?season=2024&week=1")
    try:
        response = requests.get(f"{API_BASE}/nfl/snap-counts?season=2024&week=1", timeout=30)
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ SUCCESS - Response keys: {list(data.keys())}")
            
            # Show keys preview of response.data (first element if array)
            response_data = data.get('data', [])
            if isinstance(response_data, list) and len(response_data) > 0:
                first_element = response_data[0]
                print(f"   📋 First element keys: {list(first_element.keys()) if isinstance(first_element, dict) else 'Not a dict'}")
                print(f"   📊 Total elements in data array: {len(response_data)}")
            elif isinstance(response_data, dict):
                print(f"   📋 Data object keys: {list(response_data.keys())}")
            else:
                print(f"   📋 Data type: {type(response_data)}, Value: {response_data}")
            
            results.append(("snap-counts", True, f"Status {response.status_code}, {len(response_data) if isinstance(response_data, list) else 'N/A'} items"))
        else:
            print(f"   ❌ FAILED - HTTP {response.status_code}")
            print(f"   Error: {response.text}")
            results.append(("snap-counts", False, f"HTTP {response.status_code}: {response.text}"))
            
    except Exception as e:
        print(f"   ❌ FAILED - Exception: {str(e)}")
        results.append(("snap-counts", False, f"Exception: {str(e)}"))
    
    # 3) Call GET /api/nfl/dfs/salaries?season=2024&week=1 and GET /api/nfl/dfs/projections?season=2024&week=1
    print("\n3) Testing DFS endpoints")
    
    # Test salaries
    print("   3a) GET /api/nfl/dfs/salaries?season=2024&week=1")
    try:
        response = requests.get(f"{API_BASE}/nfl/dfs/salaries?season=2024&week=1", timeout=30)
        print(f"      Status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"      ✅ SUCCESS")
            results.append(("dfs-salaries", True, f"Status {response.status_code}"))
        elif response.status_code in [404, 501]:
            print(f"      ⚠️  Expected failure (404/501) - OK to ignore")
            results.append(("dfs-salaries", True, f"Expected failure: {response.status_code}"))
        else:
            print(f"      ❌ Unexpected status: {response.status_code}")
            results.append(("dfs-salaries", False, f"Unexpected status: {response.status_code}"))
            
    except Exception as e:
        print(f"      ❌ Exception: {str(e)}")
        results.append(("dfs-salaries", False, f"Exception: {str(e)}"))
    
    # Test projections
    print("   3b) GET /api/nfl/dfs/projections?season=2024&week=1")
    try:
        response = requests.get(f"{API_BASE}/nfl/dfs/projections?season=2024&week=1", timeout=30)
        print(f"      Status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"      ✅ SUCCESS")
            results.append(("dfs-projections", True, f"Status {response.status_code}"))
        elif response.status_code in [404, 501]:
            print(f"      ⚠️  Expected failure (404/501) - OK to ignore")
            results.append(("dfs-projections", True, f"Expected failure: {response.status_code}"))
        else:
            print(f"      ❌ Unexpected status: {response.status_code}")
            results.append(("dfs-projections", False, f"Unexpected status: {response.status_code}"))
            
    except Exception as e:
        print(f"      ❌ Exception: {str(e)}")
        results.append(("dfs-projections", False, f"Exception: {str(e)}"))
    
    # 4) Call GET /api/data/aggregate?season=2024&week=1&limit=5 and show items count and keys from first item
    print("\n4) Testing GET /api/data/aggregate?season=2024&week=1&limit=5")
    try:
        response = requests.get(f"{API_BASE}/data/aggregate?season=2024&week=1&limit=5", timeout=30)
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ SUCCESS - Response keys: {list(data.keys())}")
            
            # Show items count and keys from first item
            items = data.get('items', [])
            count = data.get('count', 0)
            print(f"   📊 Items count: {len(items)} (returned), Total count: {count}")
            
            if len(items) > 0:
                first_item = items[0]
                if isinstance(first_item, dict):
                    print(f"   📋 First item keys: {list(first_item.keys())}")
                    # Show a few sample values
                    sample_data = {}
                    for key in list(first_item.keys())[:8]:  # Show first 8 keys
                        sample_data[key] = first_item[key]
                    print(f"   📝 First item sample data: {sample_data}")
                else:
                    print(f"   📋 First item type: {type(first_item)}, Value: {first_item}")
            else:
                print(f"   📋 No items returned")
            
            results.append(("data-aggregate", True, f"Status {response.status_code}, {len(items)} items returned"))
        else:
            print(f"   ❌ FAILED - HTTP {response.status_code}")
            print(f"   Error: {response.text}")
            results.append(("data-aggregate", False, f"HTTP {response.status_code}: {response.text}"))
            
    except Exception as e:
        print(f"   ❌ FAILED - Exception: {str(e)}")
        results.append(("data-aggregate", False, f"Exception: {str(e)}"))
    
    # Summary
    print("\n" + "=" * 60)
    print("🏆 TANK01 API TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, success, _ in results if success)
    total = len(results)
    
    for endpoint, success, details in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {endpoint} - {details}")
    
    print(f"\n📊 Results: {passed}/{total} endpoints working")
    print(f"🎯 Success Rate: {(passed/total)*100:.1f}%")
    
    if passed < total:
        print("\n⚠️  If any endpoints fail due to endpoint naming, examine error bodies")
        print("   and report exact error so main agent can adjust endpoint names quickly.")
    
    print(f"\nTest completed at: {datetime.now().isoformat()}")
    
    return passed == total

def main():
    """Main test execution"""
    success = test_tank01_endpoints()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()