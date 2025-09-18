#!/usr/bin/env python3
"""
Create sample DFS pricing data for testing
"""

import sqlite3
import random

def create_sample_dfs_data():
    """Create sample DFS pricing data"""
    con = sqlite3.connect("nfl_data.db")
    cursor = con.cursor()
    
    # Get existing players from the database
    cursor.execute("""
        SELECT DISTINCT player_name, team, position 
        FROM fantasy_points 
        WHERE season = 2024 
        ORDER BY player_name
        LIMIT 200
    """)
    
    players = cursor.fetchall()
    print(f"Found {len(players)} players to create DFS data for...")
    
    # Salary ranges by position
    salary_ranges = {
        'QB': (6000, 9500),
        'RB': (4000, 9000), 
        'WR': (4000, 8500),
        'TE': (3000, 7000),
        'K': (4500, 5500),
        'DST': (3500, 5000)
    }
    
    total_inserted = 0
    
    for week in range(1, 18):  # Weeks 1-17
        print(f"Creating sample data for Week {week}...")
        
        for player_name, team, position in players:
            if position in salary_ranges:
                min_sal, max_sal = salary_ranges[position]
                
                # Create realistic salary with some week-to-week variation
                base_salary = random.randint(min_sal, max_sal)
                week_variation = random.randint(-500, 500)
                final_salary = max(min_sal, min(max_sal, base_salary + week_variation))
                
                # Round to nearest 100
                final_salary = round(final_salary / 100) * 100
                
                try:
                    cursor.execute("""
                        INSERT OR REPLACE INTO dfs_pricing 
                        (season, week, date_str, player_name, team, position, dk_salary)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, [
                        2024,
                        week,
                        f"2024{week:02d}01",  # Fake date
                        player_name,
                        team,
                        position,
                        final_salary
                    ])
                    total_inserted += 1
                except Exception as e:
                    print(f"Error inserting {player_name}: {e}")
    
    con.commit()
    con.close()
    
    print(f"✅ Created {total_inserted:,} sample DFS pricing records")

if __name__ == "__main__":
    create_sample_dfs_data()
