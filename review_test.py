#!/usr/bin/env python3
"""
Focused test for review request: Test GET /api/data/aggregate?season=2024&week=1&limit=50
Show count and first 3 sample rows (Player, TEAM, FPTS). If success, also call with limit=5 to verify cache.
"""

import requests
import json
import sys
from datetime import datetime

# Get backend URL from environment - use production URL for testing
BACKEND_URL = "https://ff-simplified.preview.emergentagent.com"
API_BASE = f"{BACKEND_URL}/api"

def test_aggregate_endpoint():
    """Test the specific review request for /api/data/aggregate endpoint"""
    print("🏈 Testing GET /api/data/aggregate?season=2024&week=1&limit=50")
    print("=" * 70)
    
    # Test 1: Call with limit=50
    print("\n1️⃣ Testing GET /api/data/aggregate?season=2024&week=1&limit=50")
    try:
        response = requests.get(f"{API_BASE}/data/aggregate?season=2024&week=1&limit=50", timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Status: {response.status_code}")
            
            # Extract key information
            items = data.get("items", [])
            count = data.get("count", 0)
            season = data.get("season", "N/A")
            week = data.get("week", "N/A")
            
            print(f"   📊 Total Count: {count}")
            print(f"   📋 Items Returned: {len(items)}")
            print(f"   🗓️ Season: {season}, Week: {week}")
            
            # Show first 3 sample rows (Player, TEAM, FPTS)
            if len(items) >= 3:
                print(f"\n   🏈 First 3 Sample Rows (Player, TEAM, FPTS):")
                for i, item in enumerate(items[:3]):
                    player = item.get("Player", "N/A")
                    team = item.get("TEAM", "N/A") 
                    fpts = item.get("FPTS", "N/A")
                    pos = item.get("Pos", "N/A")
                    
                    print(f"      Row {i+1}: {player} ({team}) - {fpts} FPTS [{pos}]")
                
                # Test 2: Call with limit=5 to verify cache
                print(f"\n2️⃣ Testing GET /api/data/aggregate?season=2024&week=1&limit=5 (cache verification)")
                try:
                    cache_response = requests.get(f"{API_BASE}/data/aggregate?season=2024&week=1&limit=5", timeout=10)
                    
                    if cache_response.status_code == 200:
                        cache_data = cache_response.json()
                        cache_items = cache_data.get("items", [])
                        cache_count = cache_data.get("count", 0)
                        
                        print(f"   ✅ Cache Status: {cache_response.status_code}")
                        print(f"   📊 Cache Count: {cache_count}")
                        print(f"   📋 Cache Items: {len(cache_items)}")
                        
                        # Verify cache consistency (count should be same, items should be subset)
                        cache_consistent = (cache_count == count) and (len(cache_items) == 5)
                        print(f"   🔄 Cache Consistent: {'✅ YES' if cache_consistent else '❌ NO'}")
                        
                        if len(cache_items) >= 3:
                            print(f"\n   🏈 First 3 Cached Rows (Player, TEAM, FPTS):")
                            for i, item in enumerate(cache_items[:3]):
                                player = item.get("Player", "N/A")
                                team = item.get("TEAM", "N/A")
                                fpts = item.get("FPTS", "N/A")
                                pos = item.get("Pos", "N/A")
                                
                                print(f"      Row {i+1}: {player} ({team}) - {fpts} FPTS [{pos}]")
                        
                        # Final summary
                        print(f"\n🎯 SUMMARY:")
                        print(f"   • Total players available: {count}")
                        print(f"   • First call returned: {len(items)} items")
                        print(f"   • Cache call returned: {len(cache_items)} items")
                        print(f"   • Cache working: {'✅ YES' if cache_consistent else '❌ NO'}")
                        print(f"   • Data populated: {'✅ YES' if count > 0 else '❌ NO'}")
                        
                        return True
                        
                    else:
                        print(f"   ❌ Cache Status: {cache_response.status_code}")
                        print(f"   📄 Cache Error: {cache_response.text}")
                        return False
                        
                except Exception as e:
                    print(f"   ❌ Cache Error: {str(e)}")
                    return False
                    
            else:
                print(f"   ⚠️ Insufficient data: Only {len(items)} items returned (need at least 3)")
                return False
                
        else:
            print(f"   ❌ Status: {response.status_code}")
            print(f"   📄 Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        return False

def main():
    """Main test execution"""
    print(f"🕐 Test started at: {datetime.now().isoformat()}")
    print(f"🌐 Testing backend at: {API_BASE}")
    
    success = test_aggregate_endpoint()
    
    print(f"\n🕐 Test completed at: {datetime.now().isoformat()}")
    print(f"🏆 Result: {'✅ SUCCESS' if success else '❌ FAILED'}")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)