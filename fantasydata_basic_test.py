#!/usr/bin/env python3
"""
FantasyData Basic Scraping Test
Tests the basic leaders page that returned HTTP 200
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

async def test_basic_scraping():
    """Test basic FantasyData scraping"""
    print("🔍 FANTASYDATA BASIC SCRAPING TEST")
    print("=" * 60)
    
    LEADERS_URL = "https://fantasydata.com/nfl/fantasy-football-leaders"
    
    async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
        
        print("\n1️⃣ Testing basic leaders page (no parameters)")
        try:
            response = await client.get(LEADERS_URL)
            print(f"   Status Code: {response.status_code}")
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Look for data tables
                tables = soup.find_all('table')
                print(f"   📊 Found {len(tables)} table(s)")
                
                if tables:
                    table = tables[0]
                    
                    # Get headers
                    header_row = table.find('tr')
                    if header_row:
                        headers = [th.get_text(strip=True) for th in header_row.find_all(['th', 'td'])]
                        print(f"   📋 Headers: {headers}")
                    
                    # Get data rows
                    all_rows = table.find_all('tr')
                    data_rows = all_rows[1:] if len(all_rows) > 1 else []  # Skip header row
                    print(f"   📊 Data rows: {len(data_rows)}")
                    
                    if data_rows:
                        parsed_count = 0
                        for i, tr in enumerate(data_rows[:10]):  # First 10 rows
                            tds = tr.find_all(['td', 'th'])
                            if len(tds) >= 3:  # At least 3 columns
                                values = [td.get_text(strip=True) for td in tds]
                                
                                # Try to identify player data
                                player_name = None
                                position = None
                                team = None
                                fpts = None
                                
                                # Common patterns for player data
                                for j, val in enumerate(values):
                                    if val and len(val) > 2:
                                        # Look for position indicators
                                        if val in ['QB', 'RB', 'WR', 'TE', 'K', 'DST']:
                                            position = val
                                        # Look for team abbreviations (3 chars, all caps)
                                        elif len(val) == 3 and val.isupper():
                                            team = val
                                        # Look for fantasy points (decimal number)
                                        elif '.' in val and try_float(val) is not None:
                                            fpts = try_float(val)
                                        # Assume first non-numeric, non-position field is player name
                                        elif not player_name and not val.replace('.', '').replace('-', '').isdigit():
                                            if val not in ['QB', 'RB', 'WR', 'TE', 'K', 'DST'] and len(val) > 3:
                                                player_name = val
                                
                                if player_name:
                                    print(f"   👤 Row {i+1}: {player_name} | {position or 'N/A'} | {team or 'N/A'} | {fpts or 'N/A'} FPTS")
                                    parsed_count += 1
                                else:
                                    print(f"   📄 Row {i+1}: {' | '.join(values[:5])}")  # Show first 5 columns
                        
                        print(f"   ✅ Identified {parsed_count} potential player records")
                        
                        if parsed_count > 0:
                            return True
                    else:
                        print("   ❌ No data rows found")
                else:
                    print("   ❌ No tables found")
                    
                    # Check page content for clues
                    page_text = soup.get_text()[:1000]  # First 1000 chars
                    print(f"   📄 Page content sample: {page_text[:200]}...")
                    
            else:
                print(f"   ❌ Failed: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   💥 Exception: {str(e)}")
            return False
        
        print("\n2️⃣ Testing with scope=season parameter")
        try:
            response = await client.get(f"{LEADERS_URL}?scope=season")
            print(f"   Status Code: {response.status_code}")
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                tables = soup.find_all('table')
                print(f"   📊 Tables found: {len(tables)}")
                
                if tables:
                    table = tables[0]
                    rows = table.find_all('tr')
                    print(f"   📊 Rows in table: {len(rows)}")
                    
                    # Sample first few rows
                    for i, tr in enumerate(rows[:3]):
                        tds = tr.find_all(['td', 'th'])
                        values = [td.get_text(strip=True) for td in tds]
                        print(f"   📄 Row {i}: {' | '.join(values[:5])}")
            
        except Exception as e:
            print(f"   💥 Exception: {str(e)}")
    
    return False

if __name__ == "__main__":
    result = asyncio.run(test_basic_scraping())
    if result:
        print("\n✅ Basic FantasyData scraping works!")
    else:
        print("\n❌ Need to investigate further")