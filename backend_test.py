#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for Fantasy Football Draft Prep
Tests all new structured data endpoints and existing functionality
"""

import requests
import json
import sys
import os
from datetime import datetime

# Get backend URL from environment
BACKEND_URL = os.getenv('REACT_APP_BACKEND_URL', 'https://gridiron-prep.preview.emergentagent.com')
API_BASE = f"{BACKEND_URL}/api"

class DraftPrepAPITester:
    def __init__(self):
        self.passed_tests = 0
        self.failed_tests = 0
        self.test_results = []
        
    def log_test(self, test_name, passed, details=""):
        """Log test result"""
        status = "✅ PASS" if passed else "❌ FAIL"
        result = {
            "test": test_name,
            "status": status,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        
        if passed:
            self.passed_tests += 1
        else:
            self.failed_tests += 1
            
        print(f"{status}: {test_name}")
        if details:
            print(f"   Details: {details}")
    
    def test_endpoint(self, endpoint, expected_keys=None, test_name=None):
        """Generic endpoint tester"""
        if not test_name:
            test_name = f"GET {endpoint}"
            
        try:
            response = requests.get(f"{API_BASE}{endpoint}", timeout=10)
            
            if response.status_code != 200:
                self.log_test(test_name, False, f"HTTP {response.status_code}: {response.text}")
                return None
                
            data = response.json()
            
            # Check for expected keys if provided
            if expected_keys:
                missing_keys = []
                for key in expected_keys:
                    if key not in data:
                        missing_keys.append(key)
                        
                if missing_keys:
                    self.log_test(test_name, False, f"Missing keys: {missing_keys}")
                    return None
            
            # Check if data is not empty (except for versions which can be empty)
            if not data or (isinstance(data, dict) and not any(data.values()) and "versions" not in endpoint):
                self.log_test(test_name, False, "Empty response data")
                return None
                
            self.log_test(test_name, True, f"Returned {len(data)} top-level items")
            return data
            
        except requests.exceptions.RequestException as e:
            self.log_test(test_name, False, f"Request failed: {str(e)}")
            return None
        except json.JSONDecodeError as e:
            self.log_test(test_name, False, f"Invalid JSON response: {str(e)}")
            return None
        except Exception as e:
            self.log_test(test_name, False, f"Unexpected error: {str(e)}")
            return None

    def test_basic_endpoints(self):
        """Test basic API functionality"""
        print("\n=== Testing Basic API Endpoints ===")
        
        # Test root endpoint
        self.test_endpoint("/", test_name="API Root Health Check")
        
        # Test existing endpoints
        self.test_endpoint("/teams", ["teams"], "Teams Endpoint")
        self.test_endpoint("/seasons", ["seasons"], "Seasons Endpoint")
        
        # Test timeline with real team
        timeline_data = self.test_endpoint("/timeline?team=ATL&center_week=16", 
                                         ["team", "timeline"], "Timeline Endpoint")
        
        if timeline_data:
            # Verify timeline structure
            timeline = timeline_data.get("timeline", {})
            if "week_16" in timeline:
                week_data = timeline["week_16"]
                if "players" in week_data:
                    players = week_data["players"]
                    positions = ["QB", "RB", "WR", "TE"]
                    has_positions = all(pos in players for pos in positions)
                    self.log_test("Timeline Player Structure", has_positions, 
                                f"Positions found: {list(players.keys())}")

    def test_draft_prep_endpoints(self):
        """Test all new Draft Prep structured data endpoints"""
        print("\n=== Testing Draft Prep Data Endpoints ===")
        
        # Test league settings endpoint
        league_data = self.test_endpoint("/draftprep/league-settings", 
                                       ["settings", "keepers", "remaining_picks"], 
                                       "League Settings & Keepers")
        
        if league_data:
            # Verify league settings structure
            settings = league_data.get("settings", {})
            required_settings = ["format", "draft_position", "scoring", "lineup"]
            missing = [key for key in required_settings if key not in settings]
            self.log_test("League Settings Structure", not missing, 
                        f"Missing: {missing}" if missing else "All required fields present")
            
            # Verify keepers data
            keepers = league_data.get("keepers", {})
            if "your_keepers" in keepers and "league_keepers" in keepers:
                your_keepers = keepers["your_keepers"]
                league_keepers = keepers["league_keepers"]
                self.log_test("Keepers Data Structure", True, 
                            f"Your keepers: {len(your_keepers)}, League keepers: {len(league_keepers)} teams")
            else:
                self.log_test("Keepers Data Structure", False, "Missing keeper data structure")

        # Test draft strategy endpoint
        strategy_data = self.test_endpoint("/draftprep/strategy", 
                                         ["round_by_round", "positional_strategy"], 
                                         "Draft Strategy")
        
        if strategy_data:
            rounds = strategy_data.get("round_by_round", {})
            self.log_test("Round-by-Round Strategy", len(rounds) > 0, 
                        f"Strategy for {len(rounds)} rounds")

        # Test values and sleepers endpoint
        values_data = self.test_endpoint("/draftprep/values-sleepers", 
                                       ["tier_1_foundational", "tier_2_calculated_gambles"], 
                                       "Values & Sleepers")
        
        if values_data:
            tier1 = values_data.get("tier_1_foundational", [])
            tier2 = values_data.get("tier_2_calculated_gambles", [])
            self.log_test("Values Tiers Structure", len(tier1) > 0 and len(tier2) > 0, 
                        f"Tier 1: {len(tier1)} players, Tier 2: {len(tier2)} players")

        # Test platform gaps endpoint
        gaps_data = self.test_endpoint("/draftprep/platform-gaps", 
                                     ["espn_values", "yahoo_values", "sleeper_values"], 
                                     "Platform ADP Gaps")
        
        if gaps_data:
            platforms = ["espn_values", "yahoo_values", "sleeper_values"]
            total_gaps = sum(len(gaps_data.get(platform, [])) for platform in platforms)
            self.log_test("Platform Gaps Data", total_gaps > 0, 
                        f"Total ADP gaps identified: {total_gaps}")

        # Test risk assessment endpoint
        risk_data = self.test_endpoint("/draftprep/risk-assessment", 
                                     ["high_risk_avoid", "medium_risk"], 
                                     "Risk Assessment")
        
        if risk_data:
            high_risk = risk_data.get("high_risk_avoid", [])
            medium_risk = risk_data.get("medium_risk", [])
            self.log_test("Risk Assessment Data", len(high_risk) > 0, 
                        f"High risk: {len(high_risk)}, Medium risk: {len(medium_risk)} players")

        # Test stacks endpoint
        stacks_data = self.test_endpoint("/draftprep/stacks", 
                                       ["recommended_stacks", "handcuff_priorities"], 
                                       "Stack Combinations")
        
        if stacks_data:
            stacks = stacks_data.get("recommended_stacks", [])
            handcuffs = stacks_data.get("handcuff_priorities", [])
            self.log_test("Stack Data Structure", len(stacks) > 0, 
                        f"Recommended stacks: {len(stacks)}, Handcuffs: {len(handcuffs)}")

        # Test opponents endpoint
        opponents_data = self.test_endpoint("/draftprep/opponents", 
                                          ["team_tendencies"], 
                                          "Opponent Analysis")
        
        if opponents_data:
            tendencies = opponents_data.get("team_tendencies", [])
            self.log_test("Opponent Tendencies", len(tendencies) > 0, 
                        f"Analyzed {len(tendencies)} opponent teams")

        # Test depth charts endpoint
        depth_data = self.test_endpoint("/draftprep/depth-charts", 
                                      ["afc_east", "afc_north"], 
                                      "NFL Depth Charts")
        
        if depth_data:
            divisions = [key for key in depth_data.keys() if key.startswith(('afc_', 'nfc_'))]
            self.log_test("Depth Charts Structure", len(divisions) > 0, 
                        f"Divisions covered: {len(divisions)}")

        # Test news alerts endpoint
        news_data = self.test_endpoint("/draftprep/news", 
                                     ["alerts"], 
                                     "News Alerts")
        
        if news_data:
            alerts = news_data.get("alerts", [])
            self.log_test("News Alerts Data", len(alerts) > 0, 
                        f"Active alerts: {len(alerts)}")

        # Test comprehensive all-data endpoint
        all_data = self.test_endpoint("/draftprep/all-data", 
                                    ["league_settings", "strategy", "values_sleepers"], 
                                    "Complete Draft Data")
        
        if all_data:
            expected_sections = [
                "league_settings", "keepers", "remaining_picks", "strategy", 
                "values_sleepers", "platform_gaps", "risk_assessment", 
                "stacks", "opponents", "depth_charts", "news"
            ]
            present_sections = [key for key in expected_sections if key in all_data]
            self.log_test("Complete Data Structure", len(present_sections) == len(expected_sections), 
                        f"Sections present: {len(present_sections)}/{len(expected_sections)}")

    def test_existing_draft_prep(self):
        """Test existing draft prep functionality"""
        print("\n=== Testing Existing Draft Prep Functionality ===")
        
        # Test GET /api/draftprep
        existing_data = self.test_endpoint("/draftprep", test_name="Existing Draft Prep GET")
        
        # Test versions endpoint
        versions_data = self.test_endpoint("/draftprep/versions", 
                                         ["versions"], 
                                         "Draft Prep Versions")

    def test_data_quality(self):
        """Test the quality and completeness of returned data"""
        print("\n=== Testing Data Quality ===")
        
        # Test league settings data quality
        try:
            response = requests.get(f"{API_BASE}/draftprep/league-settings", timeout=10)
            if response.status_code == 200:
                data = response.json()
                settings = data.get("settings", {})
                
                # Check for realistic league format
                format_str = settings.get("format", "")
                has_format = "Superflex" in format_str and "PPR" in format_str
                self.log_test("League Format Quality", has_format, 
                            f"Format: {format_str}")
                
                # Check draft position
                draft_pos = settings.get("draft_position")
                valid_position = isinstance(draft_pos, int) and 1 <= draft_pos <= 12
                self.log_test("Draft Position Validity", valid_position, 
                            f"Position: {draft_pos}")
                
                # Check lineup requirements
                lineup = settings.get("lineup", {})
                required_positions = ["QB", "RB", "WR", "TE", "FLEX"]
                has_positions = all(pos in lineup for pos in required_positions)
                self.log_test("Lineup Configuration", has_positions, 
                            f"Positions: {list(lineup.keys())}")
                
        except Exception as e:
            self.log_test("League Settings Quality Check", False, f"Error: {str(e)}")
        
        # Test values data quality
        try:
            response = requests.get(f"{API_BASE}/draftprep/values-sleepers", timeout=10)
            if response.status_code == 200:
                data = response.json()
                tier1 = data.get("tier_1_foundational", [])
                
                if tier1:
                    # Check first player data quality
                    player = tier1[0]
                    required_fields = ["player", "position", "nfl_team", "adp_rank", "rationale"]
                    has_fields = all(field in player for field in required_fields)
                    self.log_test("Player Data Quality", has_fields, 
                                f"Sample player: {player.get('player', 'Unknown')}")
                    
                    # Check for realistic ADP values
                    adp_values = [p.get("adp_rank", 0) for p in tier1 if "adp_rank" in p]
                    realistic_adp = all(1 <= adp <= 200 for adp in adp_values)
                    self.log_test("ADP Values Realistic", realistic_adp, 
                                f"ADP range: {min(adp_values) if adp_values else 0}-{max(adp_values) if adp_values else 0}")
                    
        except Exception as e:
            self.log_test("Values Data Quality Check", False, f"Error: {str(e)}")

    def run_all_tests(self):
        """Run comprehensive test suite"""
        print("🏈 Fantasy Football Draft Prep API Testing Suite")
        print("=" * 60)
        print(f"Testing backend at: {API_BASE}")
        print(f"Test started at: {datetime.now().isoformat()}")
        
        # Run test suites
        self.test_basic_endpoints()
        self.test_draft_prep_endpoints()
        self.test_existing_draft_prep()
        self.test_data_quality()
        
        # Print summary
        print("\n" + "=" * 60)
        print("🏆 TEST SUMMARY")
        print("=" * 60)
        print(f"✅ Passed: {self.passed_tests}")
        print(f"❌ Failed: {self.failed_tests}")
        print(f"📊 Total: {self.passed_tests + self.failed_tests}")
        
        success_rate = (self.passed_tests / (self.passed_tests + self.failed_tests)) * 100 if (self.passed_tests + self.failed_tests) > 0 else 0
        print(f"🎯 Success Rate: {success_rate:.1f}%")
        
        if self.failed_tests > 0:
            print("\n❌ FAILED TESTS:")
            for result in self.test_results:
                if "FAIL" in result["status"]:
                    print(f"   • {result['test']}: {result['details']}")
        
        print(f"\nTest completed at: {datetime.now().isoformat()}")
        
        # Return success status
        return self.failed_tests == 0

def main():
    """Main test execution"""
    tester = DraftPrepAPITester()
    success = tester.run_all_tests()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()