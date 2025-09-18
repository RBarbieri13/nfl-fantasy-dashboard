#!/usr/bin/env python3
"""
Load NFL snap counts data from nflverse into SQLite database.
"""
import pandas as pd
import sqlite3
import sys
from nflreadpy import load_snap_counts

def load_snap_counts_data():
    """Load snap counts data from nflverse and insert into database."""
    print("Loading snap counts data from nflverse...")
    
    try:
        # Load snap counts for recent seasons (2023-2024)
        snap_counts_df = load_snap_counts(seasons=[2023, 2024])
        print(f"Loaded {len(snap_counts_df)} snap count records")
        
        # Display sample data
        print("\nSample snap counts data:")
        print(snap_counts_df.head())
        print(f"\nColumns: {list(snap_counts_df.columns)}")
        
        # Connect to database
        conn = sqlite3.connect('nfl_data.db')
        cursor = conn.cursor()
        
        # Drop existing snap_counts table if it exists
        cursor.execute('DROP TABLE IF EXISTS snap_counts')
        
        # Create snap_counts table with the actual columns from the data
        cursor.execute('''
        CREATE TABLE snap_counts (
            season INTEGER,
            week INTEGER,
            player TEXT,
            pfr_player_id TEXT,
            team TEXT,
            position TEXT,
            offense_snaps INTEGER,
            offense_pct REAL,
            defense_snaps INTEGER,
            defense_pct REAL,
            st_snaps INTEGER,
            st_pct REAL
        )
        ''')
        
        # Select only the columns we need and that exist in the data
        columns_to_insert = [
            'season', 'week', 'player', 'pfr_player_id', 'team', 'position',
            'offense_snaps', 'offense_pct', 'defense_snaps', 'defense_pct',
            'st_snaps', 'st_pct'
        ]
        
        # Filter the dataframe to only include existing columns
        existing_columns = [col for col in columns_to_insert if col in snap_counts_df.columns]
        snap_counts_filtered = snap_counts_df[existing_columns]
        
        print(f"Inserting {len(snap_counts_filtered)} records with columns: {existing_columns}")
        
        # Insert data into database
        snap_counts_filtered.to_sql('snap_counts', conn, if_exists='append', index=False)
        
        # Verify the data was inserted
        cursor.execute('SELECT COUNT(*) FROM snap_counts')
        count = cursor.fetchone()[0]
        print(f"Successfully inserted {count} snap count records into database")
        
        # Show sample joined data
        print("\nTesting join with player_stats...")
        cursor.execute('''
        SELECT ps.player_name, ps.team, ps.week, ps.season, sc.offense_snaps, sc.defense_snaps, sc.st_snaps
        FROM player_stats ps
        LEFT JOIN snap_counts sc ON ps.player_name = sc.player 
            AND ps.team = sc.team 
            AND ps.week = sc.week 
            AND ps.season = sc.season
        WHERE sc.offense_snaps IS NOT NULL
        LIMIT 5
        ''')
        
        joined_data = cursor.fetchall()
        print(f"Found {len(joined_data)} successful joins")
        for row in joined_data:
            print(f"  {row}")
        
        conn.commit()
        conn.close()
        
        print("\n✅ Snap counts data loaded successfully!")
        
    except Exception as e:
        print(f"❌ Error loading snap counts data: {e}")
        sys.exit(1)

if __name__ == "__main__":
    load_snap_counts_data()
