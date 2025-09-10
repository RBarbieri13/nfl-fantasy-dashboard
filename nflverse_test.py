#!/usr/bin/env python3
"""
NFLVerse Ingestion Test for 2025 Week 1
Tests the specific review request requirements
"""

import requests
import json
import sys
from datetime import datetime

# Get backend URL from environment
BACKEND_URL = "https://ff-simplified.preview.emergentagent.com"
API_BASE = f"{BACKEND_URL}/api"

def test_nflverse_ingestion():
    """Test NFLVerse ingestion for 2025 Week 1 as requested"""
    print("🏈 NFLVerse 2025 Week 1 Ingestion Test")
    print("=" * 50)
    print(f"Testing backend at: {API_BASE}")
    print(f"Test started at: {datetime.now().isoformat()}")
    
    results = []
    
    # Test 1: POST /api/nflverse/load_week with JSON {"season": 2025, "week": 1}
    print("\n1) POST /api/nflverse/load_week with JSON {\"season\": 2025, \"week\": 1}")
    try:
        payload = {"season": 2025, "week": 1}
        response = requests.post(f"{API_BASE}/nflverse/load_week", 
                               json=payload, 
                               timeout=120,  # Allow up to 2 minutes for ingestion
                               headers={"Content-Type": "application/json"})
        
        print(f"   HTTP Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Response: {json.dumps(data, indent=2)}")
            
            # Extract inserted_or_updated counts
            inserted_updated = data.get("inserted_or_updated", {})
            box_scores_count = inserted_updated.get("box_scores", 0)
            snap_counts_count = inserted_updated.get("snap_counts", 0)
            
            print(f"   ✅ SUCCESS")
            print(f"   📊 Box Scores inserted/updated: {box_scores_count}")
            print(f"   📊 Snap Counts inserted/updated: {snap_counts_count}")
            
            results.append({
                "test": "NFLVerse Load Week",
                "status": "PASS",
                "http_status": response.status_code,
                "box_scores": box_scores_count,
                "snap_counts": snap_counts_count
            })
        else:
            print(f"   ❌ FAILED: HTTP {response.status_code}")
            print(f"   Error: {response.text}")
            results.append({
                "test": "NFLVerse Load Week", 
                "status": "FAIL",
                "http_status": response.status_code,
                "error": response.text
            })
            return results
            
    except requests.exceptions.Timeout:
        print("   ❌ FAILED: Request timed out after 120s")
        results.append({
            "test": "NFLVerse Load Week",
            "status": "FAIL", 
            "error": "Timeout after 120s"
        })
        return results
    except Exception as e:
        print(f"   ❌ FAILED: {str(e)}")
        results.append({
            "test": "NFLVerse Load Week",
            "status": "FAIL",
            "error": str(e)
        })
        return results
    
    # Test 2: GET /api/data/aggregate?season=2025&week=1&limit=25
    print("\n2) GET /api/data/aggregate?season=2025&week=1&limit=25")
    try:
        response = requests.get(f"{API_BASE}/data/aggregate?season=2025&week=1&limit=25", timeout=30)
        
        print(f"   HTTP Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            items = data.get("items", [])
            count = data.get("count", 0)
            
            print(f"   ✅ SUCCESS")
            print(f"   📊 Total count: {count}")
            print(f"   📊 Items returned: {len(items)}")
            
            # Report sample 5 rows with requested fields
            print(f"   📋 Sample 5 rows (Player, TEAM, Pos, FPTS, RushYds, RecYds, PassYds):")
            
            sample_rows = []
            for i, item in enumerate(items[:5]):
                if isinstance(item, dict):
                    row = {
                        "Player": item.get("Player", "NULL"),
                        "TEAM": item.get("TEAM", "NULL"),
                        "Pos": item.get("Pos", "NULL"), 
                        "FPTS": item.get("FPTS", "NULL"),
                        "RushYds": item.get("RushYds", "NULL"),
                        "RecYds": item.get("RecYds", "NULL"),
                        "PassYds": item.get("PassYds", "NULL")
                    }
                    sample_rows.append(row)
                    print(f"      Row {i+1}: {row['Player']}, {row['TEAM']}, {row['Pos']}, {row['FPTS']}, {row['RushYds']}, {row['RecYds']}, {row['PassYds']}")
            
            results.append({
                "test": "Data Aggregate 2025 Week 1",
                "status": "PASS",
                "http_status": response.status_code,
                "total_count": count,
                "items_returned": len(items),
                "sample_rows": sample_rows
            })
        else:
            print(f"   ❌ FAILED: HTTP {response.status_code}")
            print(f"   Error: {response.text}")
            results.append({
                "test": "Data Aggregate 2025 Week 1",
                "status": "FAIL",
                "http_status": response.status_code,
                "error": response.text
            })
            
    except Exception as e:
        print(f"   ❌ FAILED: {str(e)}")
        results.append({
            "test": "Data Aggregate 2025 Week 1",
            "status": "FAIL",
            "error": str(e)
        })
    
    # Test 3: Confirm /api still responds OK
    print("\n3) GET /api/ (health check)")
    try:
        response = requests.get(f"{API_BASE}/", timeout=10)
        
        print(f"   HTTP Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ SUCCESS")
            print(f"   Response: {data}")
            
            results.append({
                "test": "API Health Check",
                "status": "PASS",
                "http_status": response.status_code,
                "response": data
            })
        else:
            print(f"   ❌ FAILED: HTTP {response.status_code}")
            print(f"   Error: {response.text}")
            results.append({
                "test": "API Health Check",
                "status": "FAIL", 
                "http_status": response.status_code,
                "error": response.text
            })
            
    except Exception as e:
        print(f"   ❌ FAILED: {str(e)}")
        results.append({
            "test": "API Health Check",
            "status": "FAIL",
            "error": str(e)
        })
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)
    
    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = sum(1 for r in results if r["status"] == "FAIL")
    
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    print(f"📊 Total: {len(results)}")
    
    if failed > 0:
        print("\n❌ FAILED TESTS:")
        for result in results:
            if result["status"] == "FAIL":
                print(f"   • {result['test']}: {result.get('error', 'Unknown error')}")
    
    print(f"\nTest completed at: {datetime.now().isoformat()}")
    
    return results

def main():
    """Main test execution"""
    results = test_nflverse_ingestion()
    
    # Exit with appropriate code
    failed_count = sum(1 for r in results if r["status"] == "FAIL")
    sys.exit(0 if failed_count == 0 else 1)

if __name__ == "__main__":
    main()