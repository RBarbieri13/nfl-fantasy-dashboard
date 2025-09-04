#!/usr/bin/env python3
"""
Detailed FantasyData Ingestion Testing
Tests the specific requirements from the review request
"""

import requests
import json
import time
from datetime import datetime

# Get backend URL from environment
BACKEND_URL = "https://ff-simplified.preview.emergentagent.com"
API_BASE = f"{BACKEND_URL}/api"

def test_fantasydata_ingestion():
    """Test FantasyData ingestion as specified in review request"""
    print("🔍 DETAILED FANTASYDATA INGESTION TESTING")
    print("=" * 60)
    print(f"Testing backend at: {API_BASE}")
    print(f"Test started at: {datetime.now().isoformat()}")
    
    results = []
    
    # Test 1: Call POST /api/ingest/run with {season: 2024, week: 1}
    print("\n1️⃣ Testing POST /api/ingest/run with {season: 2024, week: 1}")
    try:
        payload = {"season": 2024, "week": 1}
        start_time = time.time()
        
        response = requests.post(f"{API_BASE}/ingest/run", 
                               json=payload, 
                               timeout=90,
                               headers={"Content-Type": "application/json"})
        
        elapsed_time = time.time() - start_time
        
        print(f"   Response time: {elapsed_time:.2f}s")
        print(f"   Status Code: {response.status_code}")
        print(f"   Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ SUCCESS: {data}")
            results.append(("Ingest Run", True, f"Success: {data}"))
        else:
            error_text = response.text
            print(f"   ❌ FAILED: HTTP {response.status_code}")
            print(f"   Error Details: {error_text}")
            
            # Check if it's a login/auth issue as specified in review
            if "login" in error_text.lower() or "auth" in error_text.lower() or "csrf" in error_text.lower():
                print("   📋 This appears to be a login/auth/CSRF issue as expected")
                
                # Try to extract HTML title if it's an HTML response
                if "html" in response.headers.get("content-type", "").lower():
                    from bs4 import BeautifulSoup
                    try:
                        soup = BeautifulSoup(error_text, 'html.parser')
                        title = soup.find('title')
                        if title:
                            print(f"   🏷️ HTML Page Title: {title.get_text().strip()}")
                        else:
                            print("   🏷️ No HTML title found in response")
                    except Exception as e:
                        print(f"   🏷️ Could not parse HTML title: {e}")
                
            results.append(("Ingest Run", False, f"HTTP {response.status_code}: {error_text[:200]}"))
            
    except requests.exceptions.Timeout:
        print("   ⏰ Request timed out after 90 seconds")
        results.append(("Ingest Run", False, "Timeout after 90s"))
    except Exception as e:
        print(f"   💥 Exception: {str(e)}")
        results.append(("Ingest Run", False, f"Exception: {str(e)}"))
    
    # Test 2: Verify /api/ingest/status returns run logs after attempting ingest
    print("\n2️⃣ Testing GET /api/ingest/status for run logs")
    try:
        response = requests.get(f"{API_BASE}/ingest/status", timeout=10)
        
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            runs = data.get("runs", [])
            print(f"   ✅ SUCCESS: Found {len(runs)} run entries")
            
            if runs:
                print("   📋 Recent runs:")
                for i, run in enumerate(runs[:3]):  # Show first 3 runs
                    print(f"      {i+1}. Type: {run.get('type', 'unknown')}, "
                          f"Status: {run.get('status', 'unknown')}, "
                          f"Created: {run.get('createdAt', 'unknown')}")
            else:
                print("   📋 No previous runs found (empty array)")
                
            results.append(("Ingest Status", True, f"Returns {len(runs)} run entries"))
        else:
            error_text = response.text
            print(f"   ❌ FAILED: HTTP {response.status_code}")
            print(f"   Error: {error_text}")
            results.append(("Ingest Status", False, f"HTTP {response.status_code}: {error_text}"))
            
    except Exception as e:
        print(f"   💥 Exception: {str(e)}")
        results.append(("Ingest Status", False, f"Exception: {str(e)}"))
    
    # Test 3: Call GET /api/data/aggregate and ensure response format remains valid
    print("\n3️⃣ Testing GET /api/data/aggregate response format")
    try:
        response = requests.get(f"{API_BASE}/data/aggregate", timeout=10)
        
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            # Check required fields
            required_fields = ["items", "count"]
            missing_fields = [field for field in required_fields if field not in data]
            
            if not missing_fields:
                items = data["items"]
                count = data["count"]
                
                # Validate data types
                if isinstance(items, list) and isinstance(count, int):
                    print(f"   ✅ SUCCESS: Valid format - {count} items in array")
                    print(f"   📋 Response structure: items (list), count (int)")
                    
                    # If there are items, check structure of first item
                    if items:
                        first_item = items[0]
                        print(f"   📋 Sample item fields: {list(first_item.keys())}")
                    
                    results.append(("Data Aggregate Format", True, f"Valid format with {count} items"))
                else:
                    print(f"   ❌ FAILED: Invalid data types - items: {type(items)}, count: {type(count)}")
                    results.append(("Data Aggregate Format", False, f"Invalid types: items={type(items)}, count={type(count)}"))
            else:
                print(f"   ❌ FAILED: Missing required fields: {missing_fields}")
                results.append(("Data Aggregate Format", False, f"Missing fields: {missing_fields}"))
                
        else:
            error_text = response.text
            print(f"   ❌ FAILED: HTTP {response.status_code}")
            print(f"   Error: {error_text}")
            results.append(("Data Aggregate Format", False, f"HTTP {response.status_code}: {error_text}"))
            
    except Exception as e:
        print(f"   💥 Exception: {str(e)}")
        results.append(("Data Aggregate Format", False, f"Exception: {str(e)}"))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 FANTASYDATA INGESTION TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, success, _ in results if success)
    failed = sum(1 for _, success, _ in results if not success)
    
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    print(f"📊 Total: {passed + failed}")
    
    print("\n📋 DETAILED RESULTS:")
    for test_name, success, details in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"   {status}: {test_name}")
        print(f"      {details}")
    
    print(f"\nTest completed at: {datetime.now().isoformat()}")
    
    return results

if __name__ == "__main__":
    test_fantasydata_ingestion()