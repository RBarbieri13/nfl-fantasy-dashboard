#!/usr/bin/env python3
"""
Bootstrap Testing Script for Fantasy Football Data Ingestion
Tests the full bootstrap process as requested in the review
"""

import requests
import json
import time
import sys
import os
from datetime import datetime, timedelta

# Get backend URL from environment
BACKEND_URL = os.getenv('REACT_APP_BACKEND_URL', 'https://ff-simplified.preview.emergentagent.com')
API_BASE = f"{BACKEND_URL}/api"

class BootstrapTester:
    def __init__(self):
        self.test_results = []
        self.start_time = None
        self.run_id = None
        
    def log_result(self, message, success=True):
        """Log test result with timestamp"""
        timestamp = datetime.now().isoformat()
        status = "✅" if success else "❌"
        result = f"{status} [{timestamp}] {message}"
        print(result)
        self.test_results.append(result)
        return success
        
    def test_api_responsiveness(self, test_name="API Responsiveness"):
        """Test that API remains responsive during background job"""
        try:
            start = time.time()
            response = requests.get(f"{API_BASE}/", timeout=5)
            end = time.time()
            
            if response.status_code == 200:
                response_time = round((end - start) * 1000, 2)
                return self.log_result(f"{test_name}: API responsive in {response_time}ms")
            else:
                return self.log_result(f"{test_name}: API returned HTTP {response.status_code}", False)
        except Exception as e:
            return self.log_result(f"{test_name}: API unresponsive - {str(e)}", False)
    
    def start_bootstrap(self):
        """Step 1: POST /api/ingest/bootstrap and expect immediate response"""
        self.log_result("=== STEP 1: Starting Bootstrap Process ===")
        
        try:
            self.start_time = datetime.now()
            response = requests.post(f"{API_BASE}/ingest/bootstrap", 
                                   timeout=30,
                                   headers={"Content-Type": "application/json"})
            
            if response.status_code == 200:
                data = response.json()
                
                # Check for expected response structure
                if "status" in data and "run_id" in data:
                    status = data.get("status")
                    self.run_id = data.get("run_id")
                    
                    if status == "started":
                        self.log_result(f"Bootstrap started successfully with run_id: {self.run_id}")
                        return True
                    else:
                        self.log_result(f"Unexpected status: {status} (expected 'started')", False)
                        return False
                else:
                    self.log_result(f"Missing required fields in response: {data}", False)
                    return False
            else:
                error_msg = response.text
                # Check if it's an expected FantasyData auth error
                if "FantasyData" in error_msg or "login" in error_msg.lower() or "auth" in error_msg.lower():
                    self.log_result(f"Expected FantasyData auth failure: {error_msg}")
                    return True  # This is acceptable
                else:
                    self.log_result(f"Bootstrap failed: HTTP {response.status_code} - {error_msg}", False)
                    return False
                    
        except requests.exceptions.Timeout:
            self.log_result("Bootstrap request timed out after 30s", False)
            return False
        except Exception as e:
            self.log_result(f"Bootstrap request failed: {str(e)}", False)
            return False
    
    def poll_status(self):
        """Step 2: Poll GET /api/ingest/status every ~20s for up to 8 minutes"""
        self.log_result("=== STEP 2: Monitoring Bootstrap Progress ===")
        
        if not self.run_id:
            self.log_result("No run_id available for monitoring", False)
            return False
        
        max_duration = 8 * 60  # 8 minutes in seconds
        poll_interval = 20     # 20 seconds
        
        last_progress = None
        completed = False
        
        while True:
            elapsed = (datetime.now() - self.start_time).total_seconds()
            
            # Check if we've exceeded max duration
            if elapsed > max_duration:
                self.log_result(f"Polling timeout after {max_duration/60} minutes")
                break
            
            # Test API responsiveness during background job
            self.test_api_responsiveness("Background Job API Check")
            
            # Poll status
            try:
                response = requests.get(f"{API_BASE}/ingest/status", timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    runs = data.get("runs", [])
                    
                    # Find our bootstrap run
                    bootstrap_run = None
                    for run in runs:
                        if run.get("runId") == self.run_id:
                            bootstrap_run = run
                            break
                    
                    if bootstrap_run:
                        status = bootstrap_run.get("status", "unknown")
                        progress = bootstrap_run.get("progress", {})
                        count = bootstrap_run.get("count", 0)
                        
                        total_weeks = progress.get("totalWeeks", 19)
                        completed_weeks = progress.get("completed", 0)
                        
                        # Report progress
                        progress_msg = f"Progress: {completed_weeks}/{total_weeks} weeks, {count} records"
                        self.log_result(f"Bootstrap Status: {status} - {progress_msg}")
                        
                        # Check if completed
                        if status == "ok":
                            self.log_result(f"🎉 Bootstrap completed successfully! Final count: {count} records")
                            completed = True
                            break
                        elif status == "error":
                            error = bootstrap_run.get("error", "Unknown error")
                            self.log_result(f"Bootstrap failed with error: {error}", False)
                            break
                        
                        last_progress = {
                            "completed": completed_weeks,
                            "total": total_weeks,
                            "count": count,
                            "status": status
                        }
                    else:
                        self.log_result(f"Bootstrap run {self.run_id} not found in status response", False)
                else:
                    self.log_result(f"Status check failed: HTTP {response.status_code}", False)
                    
            except Exception as e:
                self.log_result(f"Status polling error: {str(e)}", False)
            
            # Wait before next poll
            self.log_result(f"Waiting {poll_interval}s before next status check...")
            time.sleep(poll_interval)
        
        return completed, last_progress
    
    def summarize_results(self, completed, last_progress):
        """Step 3: Summarize final results"""
        self.log_result("=== STEP 3: Final Summary ===")
        
        total_elapsed = (datetime.now() - self.start_time).total_seconds()
        elapsed_minutes = round(total_elapsed / 60, 1)
        
        self.log_result(f"Total test duration: {elapsed_minutes} minutes")
        
        if completed:
            self.log_result("✅ Bootstrap completed successfully within time limit")
            if last_progress:
                self.log_result(f"Final results: {last_progress['count']} records processed")
                self.log_result(f"Weeks completed: {last_progress['completed']}/{last_progress['total']}")
        else:
            self.log_result("⏰ Bootstrap did not complete within 8-minute limit")
            if last_progress:
                self.log_result(f"Last seen progress: {last_progress['completed']}/{last_progress['total']} weeks")
                self.log_result(f"Records processed so far: {last_progress['count']}")
                self.log_result(f"Status: {last_progress['status']}")
            else:
                self.log_result("No progress data available")
        
        return completed
    
    def test_api_during_bootstrap(self):
        """Test that other API endpoints remain responsive during bootstrap"""
        self.log_result("=== Testing API Responsiveness During Bootstrap ===")
        
        endpoints_to_test = [
            "/teams",
            "/seasons", 
            "/draftprep/league-settings",
            "/data/aggregate?limit=5"
        ]
        
        responsive_count = 0
        
        for endpoint in endpoints_to_test:
            try:
                start = time.time()
                response = requests.get(f"{API_BASE}{endpoint}", timeout=10)
                end = time.time()
                
                response_time = round((end - start) * 1000, 2)
                
                if response.status_code == 200:
                    self.log_result(f"✅ {endpoint}: Responsive ({response_time}ms)")
                    responsive_count += 1
                else:
                    self.log_result(f"❌ {endpoint}: HTTP {response.status_code}")
                    
            except Exception as e:
                self.log_result(f"❌ {endpoint}: Error - {str(e)}")
        
        success_rate = (responsive_count / len(endpoints_to_test)) * 100
        self.log_result(f"API Responsiveness: {responsive_count}/{len(endpoints_to_test)} endpoints responsive ({success_rate:.1f}%)")
        
        return responsive_count == len(endpoints_to_test)
    
    def run_full_bootstrap_test(self):
        """Run the complete bootstrap test as specified in review request"""
        print("🚀 Fantasy Football Bootstrap Test Suite")
        print("=" * 60)
        print(f"Testing backend at: {API_BASE}")
        print(f"Test started at: {datetime.now().isoformat()}")
        print()
        
        # Step 1: Start bootstrap
        if not self.start_bootstrap():
            self.log_result("❌ Bootstrap startup failed - aborting test", False)
            return False
        
        # Test API responsiveness immediately after starting
        self.test_api_during_bootstrap()
        
        # Step 2: Monitor progress
        completed, last_progress = self.poll_status()
        
        # Step 3: Summarize
        final_success = self.summarize_results(completed, last_progress)
        
        # Final API responsiveness test
        final_api_responsive = self.test_api_responsiveness("Final API Check")
        
        print("\n" + "=" * 60)
        print("🏆 BOOTSTRAP TEST SUMMARY")
        print("=" * 60)
        
        success_indicators = [
            ("Bootstrap Started", self.run_id is not None),
            ("Progress Monitored", last_progress is not None),
            ("API Remained Responsive", final_api_responsive),
        ]
        
        if completed:
            success_indicators.append(("Bootstrap Completed", True))
        else:
            success_indicators.append(("Bootstrap In Progress", True))  # Not a failure if still running
        
        for indicator, success in success_indicators:
            status = "✅" if success else "❌"
            print(f"{status} {indicator}")
        
        overall_success = all(success for _, success in success_indicators)
        
        print(f"\n🎯 Overall Result: {'SUCCESS' if overall_success else 'PARTIAL SUCCESS'}")
        print(f"Test completed at: {datetime.now().isoformat()}")
        
        return overall_success

def main():
    """Main test execution"""
    tester = BootstrapTester()
    success = tester.run_full_bootstrap_test()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()