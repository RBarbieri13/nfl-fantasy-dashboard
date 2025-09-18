#!/usr/bin/env python3
"""
Load DFS Pricing Data into Database
Pre-loads DraftKings salary data for all weeks to avoid API rate limits
"""

import sqlite3
import requests
import json
from datetime import datetime, timedelta
import time

# API Configuration
RAPIDAPI_KEY = "31cd7fd5cfmsh0039d0aaa4b3cf4p187526jsn4273673a1752"
RAPIDAPI_HOST = "tank01-nfl-live-in-game-real-time-statistics-nfl.p.rapidapi.com"

def get_week_dates_2024():
    """Get dates for each NFL week in 2024"""
    # NFL 2024 season dates
    week_dates = {
        1: "20240905",   # Week 1: Sep 5
        2: "20240912",   # Week 2: Sep 12
        3: "20240919",   # Week 3: Sep 19
        4: "20240926",   # Week 4: Sep 26
        5: "20241003",   # Week 5: Oct 3
        6: "20241010",   # Week 6: Oct 10
        7: "20241017",   # Week 7: Oct 17
        8: "20241024",   # Week 8: Oct 24
        9: "20241031",   # Week 9: Oct 31
        10: "20241107",  # Week 10: Nov 7
        11: "20241114",  # Week 11: Nov 14
        12: "20241121",  # Week 12: Nov 21
        13: "20241128",  # Week 13: Nov 28
        14: "20241205",  # Week 14: Dec 5
        15: "20241212",  # Week 15: Dec 12
        16: "20241219",  # Week 16: Dec 19
        17: "20241226",  # Week 17: Dec 26
        18: "20250102",  # Week 18: Jan 2
        # Playoffs
        19: "20250111",  # Wild Card
        20: "20250118",  # Divisional
        21: "20250125",  # Conference Championships
        22: "20250201",  # Super Bowl
    }
    return week_dates

def create_dfs_table():
    """Create DFS pricing table"""
    con = sqlite3.connect("nfl_data.db")
    cursor = con.cursor()
    
    # Drop existing table if it exists
    cursor.execute("DROP TABLE IF EXISTS dfs_pricing")
    
    # Create new table
    cursor.execute("""
        CREATE TABLE dfs_pricing (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            season INTEGER NOT NULL,
            week INTEGER NOT NULL,
            date_str TEXT NOT NULL,
            player_name TEXT NOT NULL,
            team TEXT NOT NULL,
            position TEXT NOT NULL,
            dk_salary INTEGER,
            fd_salary INTEGER,
            yahoo_salary INTEGER,
            player_id TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(season, week, player_name, team, position)
        )
    """)
    
    # Create indexes for faster queries
    cursor.execute("CREATE INDEX idx_dfs_season_week ON dfs_pricing(season, week)")
    cursor.execute("CREATE INDEX idx_dfs_player_team ON dfs_pricing(player_name, team)")
    cursor.execute("CREATE INDEX idx_dfs_position ON dfs_pricing(position)")
    
    con.commit()
    con.close()
    print("✅ Created dfs_pricing table")

def fetch_dfs_data_for_date(date_str):
    """Fetch DFS data from API for a specific date"""
    url = f"https://{RAPIDAPI_HOST}/getNFLDFS"
    
    headers = {
        'x-rapidapi-key': RAPIDAPI_KEY,
        'x-rapidapi-host': RAPIDAPI_HOST
    }
    
    params = {'date': date_str}
    
    try:
        print(f"  Fetching DFS data for {date_str}...")
        response = requests.get(url, headers=headers, params=params, timeout=15)
        
        if response.status_code == 429:
            print(f"  ⚠️  Rate limited for {date_str}, skipping...")
            return []
        
        response.raise_for_status()
        data = response.json()
        
        players = []
        if 'draftkings' in data and data['draftkings']:
            for player in data['draftkings']:
                players.append({
                    'player_name': player.get('longName', ''),
                    'team': player.get('team', ''),
                    'position': player.get('pos', ''),
                    'dk_salary': int(player.get('salary', 0)) if player.get('salary', '0').isdigit() else 0,
                    'player_id': player.get('playerID', '')
                })
        
        print(f"  ✅ Found {len(players)} players for {date_str}")
        return players
        
    except Exception as e:
        print(f"  ❌ Error fetching {date_str}: {str(e)}")
        return []

def load_dfs_data():
    """Load DFS data for all weeks"""
    con = sqlite3.connect("nfl_data.db")
    cursor = con.cursor()
    
    week_dates = get_week_dates_2024()
    total_players = 0
    
    for week, date_str in week_dates.items():
        print(f"\n📅 Processing Week {week} ({date_str})...")
        
        # Check if we already have data for this week
        cursor.execute("""
            SELECT COUNT(*) FROM dfs_pricing 
            WHERE season = 2024 AND week = ?
        """, [week])
        
        existing_count = cursor.fetchone()[0]
        if existing_count > 0:
            print(f"  ⏭️  Already have {existing_count} players for Week {week}, skipping...")
            continue
        
        # Fetch new data
        players = fetch_dfs_data_for_date(date_str)
        
        if not players:
            print(f"  ⚠️  No data returned for Week {week}")
            continue
        
        # Insert data
        for player in players:
            try:
                cursor.execute("""
                    INSERT OR REPLACE INTO dfs_pricing 
                    (season, week, date_str, player_name, team, position, dk_salary, player_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, [
                    2024,
                    week,
                    date_str,
                    player['player_name'],
                    player['team'],
                    player['position'],
                    player['dk_salary'],
                    player['player_id']
                ])
            except Exception as e:
                print(f"    ❌ Error inserting {player['player_name']}: {str(e)}")
        
        con.commit()
        total_players += len(players)
        print(f"  ✅ Inserted {len(players)} players for Week {week}")
        
        # Rate limiting: wait between requests
        time.sleep(2)
    
    con.close()
    print(f"\n🎉 DFS data loading complete! Total players: {total_players}")

def verify_data():
    """Verify loaded data"""
    con = sqlite3.connect("nfl_data.db")
    cursor = con.cursor()
    
    # Get summary stats
    cursor.execute("""
        SELECT 
            COUNT(*) as total_records,
            COUNT(DISTINCT week) as weeks_loaded,
            COUNT(DISTINCT player_name) as unique_players,
            MIN(dk_salary) as min_salary,
            MAX(dk_salary) as max_salary,
            AVG(dk_salary) as avg_salary
        FROM dfs_pricing 
        WHERE season = 2024
    """)
    
    stats = cursor.fetchone()
    
    print(f"\n📊 DFS Data Summary:")
    print(f"  Total Records: {stats[0]:,}")
    print(f"  Weeks Loaded: {stats[1]}")
    print(f"  Unique Players: {stats[2]:,}")
    print(f"  Salary Range: ${stats[3]:,} - ${stats[4]:,}")
    print(f"  Average Salary: ${stats[5]:,.0f}")
    
    # Sample of recent data
    cursor.execute("""
        SELECT week, player_name, team, position, dk_salary
        FROM dfs_pricing 
        WHERE season = 2024 AND dk_salary > 8000
        ORDER BY dk_salary DESC
        LIMIT 10
    """)
    
    print(f"\n🏆 Top 10 Highest Salaries:")
    for row in cursor.fetchall():
        week, name, team, pos, salary = row
        print(f"  Week {week}: {name} ({pos}, {team}) - ${salary:,}")
    
    con.close()

if __name__ == "__main__":
    print("🏈 Starting DFS Pricing Data Load...")
    
    # Create table
    create_dfs_table()
    
    # Load data
    load_dfs_data()
    
    # Verify results
    verify_data()
    
    print("\n✅ DFS pricing data load complete!")
