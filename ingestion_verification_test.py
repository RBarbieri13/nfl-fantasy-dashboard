#!/usr/bin/env python3
"""
Ingestion Verification Test - Specific to Review Request
Verifies ingestion is populating MongoDB so users can see data in Data Table
"""

import requests
import json
import sys
import os
from datetime import datetime

# Get backend URL from environment
BACKEND_URL = os.getenv('REACT_APP_BACKEND_URL', 'https://ff-simplified.preview.emergentagent.com')
API_BASE = f"{BACKEND_URL}/api"

def test_ingestion_verification():
    """
    Execute the specific tests requested in the review:
    1) GET /api/ingest/status and report last bootstrap run state
    2) Query DB through API: GET /api/data/aggregate?season=2024&week=1&limit=5 and paste a sample item
    3) Try weeks 2,3 to confirm data
    4) If empty, try POST /api/ingest/run {season:2024, week:1} again and re-check
    5) Check season=2025&week=1 for DFS-only fields (DKSalary/DKProj)
    6) If endpoints return data but UI is empty, note frontend filtering/mode state
    """
    
    print("🔍 INGESTION VERIFICATION TEST")
    print("=" * 60)
    print(f"Testing backend at: {API_BASE}")
    print(f"Test started at: {datetime.now().isoformat()}")
    
    results = []
    
    # Test 1: GET /api/ingest/status and report last bootstrap run state
    print("\n1️⃣ CHECKING INGEST STATUS")
    print("-" * 40)
    
    try:
        response = requests.get(f"{API_BASE}/ingest/status", timeout=10)
        if response.status_code == 200:
            data = response.json()
            runs = data.get("runs", [])
            
            print(f"✅ Ingest status endpoint working")
            print(f"📊 Total runs found: {len(runs)}")
            
            if runs:
                latest_run = runs[0]  # Most recent run
                print(f"🕐 Latest run details:")
                print(f"   - Type: {latest_run.get('type', 'Unknown')}")
                print(f"   - Status: {latest_run.get('status', 'Unknown')}")
                print(f"   - Created: {latest_run.get('createdAt', 'Unknown')}")
                print(f"   - Count: {latest_run.get('count', 0)} records")
                
                if latest_run.get('type') == 'bootstrap':
                    progress = latest_run.get('progress', {})
                    print(f"   - Progress: {progress.get('completed', 0)}/{progress.get('totalWeeks', 0)} weeks")
                    
                    if latest_run.get('status') == 'running':
                        print("🔄 Bootstrap is currently RUNNING")
                    elif latest_run.get('status') == 'ok':
                        print("✅ Bootstrap completed successfully")
                    elif latest_run.get('status') == 'error':
                        print(f"❌ Bootstrap failed with error: {latest_run.get('error', 'Unknown error')}")
                        
                results.append(("Ingest Status Check", True, f"Found {len(runs)} runs, latest: {latest_run.get('status', 'Unknown')}"))
            else:
                print("⚠️ No ingestion runs found in database")
                results.append(("Ingest Status Check", True, "No runs found (empty database)"))
                
        else:
            print(f"❌ Ingest status failed: HTTP {response.status_code}")
            print(f"   Error: {response.text}")
            results.append(("Ingest Status Check", False, f"HTTP {response.status_code}: {response.text}"))
            
    except Exception as e:
        print(f"❌ Ingest status request failed: {str(e)}")
        results.append(("Ingest Status Check", False, f"Request failed: {str(e)}"))
    
    # Test 2: Query DB through API: GET /api/data/aggregate?season=2024&week=1&limit=5
    print("\n2️⃣ CHECKING DATA AGGREGATE - SEASON 2024, WEEK 1")
    print("-" * 40)
    
    try:
        response = requests.get(f"{API_BASE}/data/aggregate?season=2024&week=1&limit=5", timeout=10)
        if response.status_code == 200:
            data = response.json()
            items = data.get("items", [])
            count = data.get("count", 0)
            
            print(f"✅ Data aggregate endpoint working")
            print(f"📊 Found {count} items for season=2024, week=1")
            
            if items:
                print(f"📋 Sample item from results:")
                sample_item = items[0]
                # Print key fields from sample item
                key_fields = ["Player", "Pos", "TEAM", "FPTS", "Snaps", "DKSalary", "DKProj"]
                for field in key_fields:
                    if field in sample_item:
                        print(f"   - {field}: {sample_item[field]}")
                
                print(f"\n🔍 Full sample item structure:")
                print(json.dumps(sample_item, indent=2))
                
                results.append(("Data Aggregate 2024/Week1", True, f"Found {count} items with data"))
            else:
                print("⚠️ No data found for season=2024, week=1")
                results.append(("Data Aggregate 2024/Week1", False, "No data found"))
                
        else:
            print(f"❌ Data aggregate failed: HTTP {response.status_code}")
            print(f"   Error: {response.text}")
            results.append(("Data Aggregate 2024/Week1", False, f"HTTP {response.status_code}: {response.text}"))
            
    except Exception as e:
        print(f"❌ Data aggregate request failed: {str(e)}")
        results.append(("Data Aggregate 2024/Week1", False, f"Request failed: {str(e)}"))
    
    # Test 3: Try weeks 2,3 to confirm data exists
    print("\n3️⃣ CHECKING ADDITIONAL WEEKS (2 & 3)")
    print("-" * 40)
    
    for week in [2, 3]:
        try:
            response = requests.get(f"{API_BASE}/data/aggregate?season=2024&week={week}&limit=5", timeout=10)
            if response.status_code == 200:
                data = response.json()
                count = data.get("count", 0)
                print(f"✅ Week {week}: Found {count} items")
                results.append((f"Data Aggregate 2024/Week{week}", True, f"Found {count} items"))
            else:
                print(f"❌ Week {week}: HTTP {response.status_code}")
                results.append((f"Data Aggregate 2024/Week{week}", False, f"HTTP {response.status_code}"))
        except Exception as e:
            print(f"❌ Week {week}: Request failed: {str(e)}")
            results.append((f"Data Aggregate 2024/Week{week}", False, f"Request failed: {str(e)}"))
    
    # Test 4: Check if we need to run ingestion (if no data found above)
    has_data_2024_w1 = any(result[1] and "Found" in result[2] and int(result[2].split()[1]) > 0 
                          for result in results if "2024/Week1" in result[0])
    
    if not has_data_2024_w1:
        print("\n4️⃣ NO DATA FOUND - RUNNING INGESTION")
        print("-" * 40)
        
        try:
            payload = {"season": 2024, "week": 1}
            response = requests.post(f"{API_BASE}/ingest/run", 
                                   json=payload, 
                                   timeout=120,  # Allow 2 minutes for ingestion
                                   headers={"Content-Type": "application/json"})
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Ingestion completed successfully")
                print(f"   Status: {data.get('status', 'Unknown')}")
                print(f"   Records processed: {data.get('inserted_or_updated', 'Unknown')}")
                
                # Re-check data after ingestion
                print("\n🔄 RE-CHECKING DATA AFTER INGESTION")
                response = requests.get(f"{API_BASE}/data/aggregate?season=2024&week=1&limit=5", timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    count = data.get("count", 0)
                    items = data.get("items", [])
                    
                    print(f"📊 After ingestion: Found {count} items")
                    if items:
                        sample_item = items[0]
                        print(f"📋 Sample item after ingestion:")
                        key_fields = ["Player", "Pos", "TEAM", "FPTS", "Snaps"]
                        for field in key_fields:
                            if field in sample_item:
                                print(f"   - {field}: {sample_item[field]}")
                    
                    results.append(("Post-Ingestion Data Check", True, f"Found {count} items after ingestion"))
                else:
                    results.append(("Post-Ingestion Data Check", False, "Data still not available after ingestion"))
                    
            else:
                print(f"❌ Ingestion failed: HTTP {response.status_code}")
                print(f"   Error: {response.text}")
                results.append(("Manual Ingestion Run", False, f"HTTP {response.status_code}: {response.text}"))
                
        except Exception as e:
            print(f"❌ Ingestion request failed: {str(e)}")
            results.append(("Manual Ingestion Run", False, f"Request failed: {str(e)}"))
    else:
        print("\n4️⃣ DATA EXISTS - SKIPPING MANUAL INGESTION")
        print("-" * 40)
        print("✅ Data already present, no need to run manual ingestion")
    
    # Test 5: Check season=2025&week=1 for DFS-only fields (DKSalary/DKProj)
    print("\n5️⃣ CHECKING DFS FIELDS - SEASON 2025, WEEK 1")
    print("-" * 40)
    
    try:
        response = requests.get(f"{API_BASE}/data/aggregate?season=2025&week=1&limit=5", timeout=10)
        if response.status_code == 200:
            data = response.json()
            items = data.get("items", [])
            count = data.get("count", 0)
            
            print(f"✅ Found {count} items for season=2025, week=1")
            
            if items:
                # Check for DFS fields
                dfs_fields_found = []
                sample_item = items[0]
                
                if "DKSalary" in sample_item and sample_item["DKSalary"] is not None:
                    dfs_fields_found.append(f"DKSalary: {sample_item['DKSalary']}")
                    
                if "DKProj" in sample_item and sample_item["DKProj"] is not None:
                    dfs_fields_found.append(f"DKProj: {sample_item['DKProj']}")
                
                if dfs_fields_found:
                    print(f"✅ DFS fields found in 2025 data:")
                    for field in dfs_fields_found:
                        print(f"   - {field}")
                    results.append(("DFS Fields Check 2025", True, f"Found DFS fields: {', '.join(dfs_fields_found)}"))
                else:
                    print("⚠️ No DFS fields (DKSalary/DKProj) found in 2025 data")
                    print("📋 Available fields in sample item:")
                    for key, value in sample_item.items():
                        if value is not None:
                            print(f"   - {key}: {value}")
                    results.append(("DFS Fields Check 2025", False, "DFS fields not present"))
            else:
                print("⚠️ No data found for season=2025, week=1")
                results.append(("DFS Fields Check 2025", False, "No 2025 data found"))
                
        else:
            print(f"❌ 2025 data check failed: HTTP {response.status_code}")
            results.append(("DFS Fields Check 2025", False, f"HTTP {response.status_code}"))
            
    except Exception as e:
        print(f"❌ 2025 data request failed: {str(e)}")
        results.append(("DFS Fields Check 2025", False, f"Request failed: {str(e)}"))
    
    # Test 6: Summary and frontend implications
    print("\n6️⃣ SUMMARY & FRONTEND IMPLICATIONS")
    print("-" * 40)
    
    # Count successful data retrievals
    data_endpoints_working = sum(1 for result in results 
                               if result[1] and ("Found" in result[2] and "0 items" not in result[2]))
    
    total_data_tests = len([r for r in results if "Data Aggregate" in r[0] or "DFS Fields" in r[0]])
    
    print(f"📊 Data Availability Summary:")
    print(f"   - Working data endpoints: {data_endpoints_working}/{total_data_tests}")
    
    if data_endpoints_working > 0:
        print("✅ Backend APIs are returning data successfully")
        print("💡 If Data Table UI is still empty, this indicates:")
        print("   - Frontend filtering issues (check season/week selectors)")
        print("   - Frontend mode state problems (suggest switching to Database mode)")
        print("   - Frontend API integration issues (check network requests)")
        print("   - Frontend data parsing/display logic problems")
        results.append(("Backend Data Available", True, "APIs returning data - UI issues are frontend-related"))
    else:
        print("❌ Backend APIs are not returning data")
        print("💡 This indicates backend ingestion issues:")
        print("   - FantasyData scraping may be failing")
        print("   - MongoDB storage issues")
        print("   - Ingestion process not completing successfully")
        results.append(("Backend Data Available", False, "No data available from backend APIs"))
    
    # Final summary
    print("\n" + "=" * 60)
    print("🏆 INGESTION VERIFICATION SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for result in results if result[1])
    failed = len(results) - passed
    
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    print(f"📊 Total: {len(results)}")
    
    if failed > 0:
        print("\n❌ FAILED TESTS:")
        for result in results:
            if not result[1]:
                print(f"   • {result[0]}: {result[2]}")
    
    print(f"\nTest completed at: {datetime.now().isoformat()}")
    
    return results

def main():
    """Main test execution"""
    results = test_ingestion_verification()
    
    # Exit with appropriate code based on critical failures
    critical_failures = [r for r in results if not r[1] and "Backend Data Available" in r[0]]
    sys.exit(1 if critical_failures else 0)

if __name__ == "__main__":
    main()