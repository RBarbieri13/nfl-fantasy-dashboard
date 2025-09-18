#!/usr/bin/env python3
"""
Transfer NFL data from DuckDB to SQLite and add snap counts.
"""
import pandas as pd
import sqlite3
import duckdb
import sys
from nflreadpy import load_snap_counts

def transfer_data():
    """Transfer data from DuckDB to SQLite and add snap counts."""
    print("🔄 Transferring NFL data from DuckDB to SQLite...")
    
    try:
        # Connect to source DuckDB database
        duckdb_path = "/Users/robert.barbieri/nfl-dashboard/nfl_data.duckdb"
        duckdb_conn = duckdb.connect(duckdb_path, read_only=True)
        print(f"✅ Connected to DuckDB: {duckdb_path}")
        
        # Connect to target SQLite database
        sqlite_conn = sqlite3.connect('nfl_data.db')
        print("✅ Connected to SQLite: nfl_data.db")
        
        # List tables in DuckDB
        tables = duckdb_conn.execute("SHOW TABLES").fetch_df()
        print(f"📊 Found {len(tables)} tables in DuckDB: {tables['name'].tolist()}")
        
        # Transfer each table
        for table_name in tables['name']:
            print(f"\n🔄 Transferring table: {table_name}")
            
            # Read data from DuckDB
            df = duckdb_conn.execute(f"SELECT * FROM {table_name}").fetch_df()
            print(f"   📈 Loaded {len(df)} records from {table_name}")
            
            # Write to SQLite
            df.to_sql(table_name, sqlite_conn, if_exists='replace', index=False)
            print(f"   ✅ Transferred {len(df)} records to SQLite")
        
        # Verify transfer
        cursor = sqlite_conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        sqlite_tables = [row[0] for row in cursor.fetchall()]
        print(f"\n✅ SQLite now has {len(sqlite_tables)} tables: {sqlite_tables}")
        
        # Close DuckDB connection
        duckdb_conn.close()
        
        # Now add snap counts data
        print(f"\n🏈 Loading snap counts data from nflverse...")
        snap_counts_df = load_snap_counts(seasons=[2023, 2024])
        print(f"✅ Loaded {len(snap_counts_df)} snap count records")
        
        # Convert Polars DataFrame to Pandas if needed
        if hasattr(snap_counts_df, 'to_pandas'):
            snap_counts_df = snap_counts_df.to_pandas()
        
        # Select only the columns we need
        columns_to_keep = [
            'season', 'week', 'player', 'pfr_player_id', 'team', 'position',
            'offense_snaps', 'offense_pct', 'defense_snaps', 'defense_pct',
            'st_snaps', 'st_pct'
        ]
        
        # Filter columns that actually exist
        existing_columns = [col for col in columns_to_keep if col in snap_counts_df.columns]
        snap_counts_filtered = snap_counts_df[existing_columns]
        
        print(f"📊 Saving snap counts with columns: {existing_columns}")
        
        # Save to SQLite
        snap_counts_filtered.to_sql('snap_counts', sqlite_conn, if_exists='replace', index=False)
        
        # Verify snap counts
        cursor.execute('SELECT COUNT(*) FROM snap_counts')
        snap_count = cursor.fetchone()[0]
        print(f"✅ Inserted {snap_count} snap count records")
        
        # Test join between player_stats and snap_counts
        print(f"\n🔗 Testing data join...")
        cursor.execute('''
        SELECT COUNT(*) as join_count
        FROM fantasy_points fp
        LEFT JOIN snap_counts sc ON 
            fp.player_name = sc.player 
            AND fp.team = sc.team 
            AND fp.week = sc.week 
            AND fp.season = sc.season
        WHERE sc.offense_snaps IS NOT NULL
        ''')
        
        join_count = cursor.fetchone()[0]
        print(f"✅ Found {join_count} successful joins between fantasy points and snap counts")
        
        # Show sample joined data
        cursor.execute('''
        SELECT 
            fp.player_name, 
            fp.team, 
            fp.week, 
            fp.season,
            fp.fantasy_points_ppr,
            sc.offense_snaps, 
            sc.defense_snaps, 
            sc.st_snaps
        FROM fantasy_points fp
        LEFT JOIN snap_counts sc ON 
            fp.player_name = sc.player 
            AND fp.team = sc.team 
            AND fp.week = sc.week 
            AND fp.season = sc.season
        WHERE sc.offense_snaps IS NOT NULL
        ORDER BY fp.fantasy_points_ppr DESC
        LIMIT 5
        ''')
        
        sample_data = cursor.fetchall()
        print(f"\n📈 Sample joined data:")
        for row in sample_data:
            print(f"   {row}")
        
        sqlite_conn.commit()
        sqlite_conn.close()
        
        print(f"\n🎉 Data transfer complete!")
        print(f"✅ NFL player stats, team stats, and snap counts ready in SQLite")
        
    except Exception as e:
        print(f"❌ Error during data transfer: {e}")
        sys.exit(1)

if __name__ == "__main__":
    transfer_data()
