#!/usr/bin/env python3
"""
FantasyData Scraping Test - No Login Required
Tests if we can scrape data from FantasyData without authentication
"""

import httpx
import asyncio
from bs4 import BeautifulSoup
from uuid import uuid4

def try_float(v):
    try:
        if v is None:
            return None
        if isinstance(v, (int, float)):
            return float(v)
        sv = str(v).replace(",", "").strip()
        if sv == "":
            return None
        return float(sv)
    except Exception:
        return None

async def test_fantasydata_scraping():
    """Test scraping FantasyData without login"""
    print("🔍 FANTASYDATA SCRAPING TEST (NO LOGIN)")
    print("=" * 60)
    
    LEADERS_URL = "https://fantasydata.com/nfl/fantasy-football-leaders"
    
    async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
        
        print("\n1️⃣ Testing data scraping from leaders page")
        try:
            # Try with some common parameters that might work
            params = {
                "scope": "game",
                "page": 1,
                "season": "2024 Regular Season",
                "startWeek": 1,
                "endWeek": 1,
                "players": "All Players",
                "teams": "All Teams",
                "scoring": "PPR",
            }
            
            response = await client.get(LEADERS_URL, params=params)
            print(f"   Status Code: {response.status_code}")
            print(f"   Final URL: {response.url}")
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Look for data tables
                tables = soup.find_all('table')
                print(f"   📊 Found {len(tables)} table(s)")
                
                if tables:
                    # Try to parse the first table
                    table = tables[0]
                    headers = [th.get_text(strip=True) for th in table.find_all('th')]
                    print(f"   📋 Table headers: {headers}")
                    
                    rows = table.find_all('tr')
                    data_rows = [tr for tr in rows if tr.find_all('td')]
                    print(f"   📊 Data rows found: {len(data_rows)}")
                    
                    if data_rows and len(data_rows) > 0:
                        # Parse first few rows
                        parsed_players = []
                        for i, tr in enumerate(data_rows[:5]):  # First 5 rows
                            tds = tr.find_all('td')
                            if len(tds) >= 5:
                                values = [td.get_text(strip=True) for td in tds]
                                
                                # Create data dict
                                data = {headers[j] if j < len(headers) else f"col{j}": values[j] 
                                       for j in range(len(values))}
                                
                                # Normalize common fields
                                player_data = {
                                    "_id": str(uuid4()),
                                    "Season": "2024",
                                    "Week": "1",
                                    "Player": data.get("Player") or data.get("Name"),
                                    "Pos": data.get("Pos") or data.get("Position"),
                                    "DATE": data.get("DATE") or data.get("Date"),
                                    "TEAM": data.get("TEAM") or data.get("Team"),
                                    "OPP": data.get("OPP") or data.get("Opp"),
                                    "FPTS": try_float(data.get("FPTS") or data.get("FPts")),
                                    "Snaps": try_float(data.get("Snaps") or data.get("Snap Cnt")),
                                }
                                
                                parsed_players.append(player_data)
                                print(f"   👤 Player {i+1}: {player_data.get('Player', 'Unknown')} - "
                                      f"{player_data.get('Pos', 'N/A')} - "
                                      f"{player_data.get('FPTS', 'N/A')} FPTS")
                        
                        if parsed_players:
                            print(f"   ✅ Successfully parsed {len(parsed_players)} players!")
                            return True
                        else:
                            print("   ❌ Could not parse any player data")
                    else:
                        print("   ❌ No data rows found in table")
                else:
                    print("   ❌ No tables found on page")
                    
                    # Check if there's any indication of why no data
                    page_text = soup.get_text()
                    if "login" in page_text.lower():
                        print("   🔒 Page mentions login - authentication may be required")
                    elif "javascript" in page_text.lower():
                        print("   🔧 Page mentions JavaScript - may be dynamically loaded")
                    else:
                        print("   📄 Page loaded but no obvious data tables")
            else:
                print(f"   ❌ Failed to load page: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   💥 Exception during scraping: {str(e)}")
            return False
        
        print("\n2️⃣ Testing different URL patterns")
        
        # Try some other potential URLs
        test_urls = [
            "https://fantasydata.com/nfl/fantasy-football-leaders?scope=season",
            "https://fantasydata.com/nfl/stats/fantasy-football-leaders",
            "https://fantasydata.com/nfl/fantasy-stats",
        ]
        
        for url in test_urls:
            try:
                response = await client.get(url)
                print(f"   {url}: HTTP {response.status_code}")
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    tables = soup.find_all('table')
                    print(f"      Tables found: {len(tables)}")
            except Exception as e:
                print(f"   {url}: Exception - {str(e)}")
    
    return False

if __name__ == "__main__":
    result = asyncio.run(test_fantasydata_scraping())
    if result:
        print("\n✅ FantasyData scraping appears to work without login!")
    else:
        print("\n❌ FantasyData scraping requires further investigation")