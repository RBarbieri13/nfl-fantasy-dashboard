#!/usr/bin/env python3
"""
Minimal FastAPI server for Fantasy Football Draft Prep
This is a backup/minimal version to restore basic functionality
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import os
import json
from datetime import datetime
import asyncio
from uuid import uuid4
import requests
from pymongo import MongoClient
from motor.motor_asyncio import AsyncIOMotorClient
import uvicorn

# Environment variables
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "test_database")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*")

# FastAPI app
app = FastAPI(title="Fantasy Football Draft Prep API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if CORS_ORIGINS == "*" else CORS_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB client
mongo_client = None
db = None

@app.on_event("startup")
async def startup_event():
    global mongo_client, db
    try:
        mongo_client = AsyncIOMotorClient(MONGO_URL)
        db = mongo_client[DB_NAME]
        print(f"Connected to MongoDB at {MONGO_URL}")
    except Exception as e:
        print(f"Failed to connect to MongoDB: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    if mongo_client:
        mongo_client.close()

# Pydantic models
class IngestRequest(BaseModel):
    season: int
    week: int

class IngestResponse(BaseModel):
    status: str
    inserted_or_updated: int = 0
    message: str = ""

# Root endpoint
@app.get("/api/")
async def root():
    return {"message": "Fantasy Football Draft Prep API", "status": "running"}

# Teams endpoint
@app.get("/api/teams")
async def get_teams():
    teams = [
        "ATL", "BUF", "CAR", "CHI", "CIN", "CLE", "DAL", "DEN", "DET", "GB",
        "HOU", "IND", "JAX", "KC", "LV", "LAC", "LAR", "MIA", "MIN", "NE",
        "NO", "NYG", "NYJ", "PHI", "PIT", "SF", "SEA", "TB", "TEN", "WAS", "ARI", "BAL"
    ]
    return {"teams": teams}

# Seasons endpoint
@app.get("/api/seasons")
async def get_seasons():
    return {"seasons": [2024, 2025]}

# Timeline endpoint (mock)
@app.get("/api/timeline")
async def get_timeline(team: str = "ATL", center_week: int = 16):
    return {
        "team": team,
        "timeline": {
            f"week_{center_week}": {
                "players": {
                    "QB": [{"name": "Mock QB", "fpts": 20.5}],
                    "RB": [{"name": "Mock RB", "fpts": 15.2}],
                    "WR": [{"name": "Mock WR", "fpts": 12.8}],
                    "TE": [{"name": "Mock TE", "fpts": 8.4}]
                }
            }
        }
    }

# Ingest status endpoint
@app.get("/api/ingest/status")
async def get_ingest_status():
    try:
        if db is None:
            return {"runs": [], "message": "Database not connected"}
        
        # Get ingestion runs from database
        collection = db["ingestion_runs"]
        runs = []
        async for run in collection.find().sort("timestamp", -1).limit(10):
            run["_id"] = str(run["_id"])  # Convert ObjectId to string
            runs.append(run)
        
        return {"runs": runs}
    except Exception as e:
        return {"runs": [], "error": str(e)}

# Ingest run endpoint
@app.post("/api/ingest/run")
async def run_ingestion(request: IngestRequest):
    try:
        if db is None:
            raise HTTPException(status_code=500, detail="Database not connected")
        
        # Mock ingestion process - simulate processing records
        season = request.season
        week = request.week
        
        # Simulate some processing time
        await asyncio.sleep(2)
        
        # Generate mock data
        mock_records = []
        positions = ["QB", "RB", "WR", "TE"]
        teams = ["ATL", "BUF", "CAR", "CHI", "CIN", "CLE", "DAL", "DEN"]
        
        for i in range(100):  # Generate 100 mock records
            pos = positions[i % len(positions)]
            team = teams[i % len(teams)]
            
            record = {
                "_id": str(uuid4()),
                "Season": str(season),
                "Week": str(week),
                "Player": f"Player_{i+1}",
                "Pos": pos,
                "DATE": f"2024-09-{(i % 30) + 1:02d}",
                "TEAM": team,
                "OPP": teams[(i + 1) % len(teams)],
                "FPTS": round(10 + (i % 25), 1),
                "Snaps": 40 + (i % 40),
                "RushAtt": 5 + (i % 15) if pos in ["RB", "QB"] else 0,
                "RushYds": 25 + (i % 75) if pos in ["RB", "QB"] else 0,
                "RushTD": (i % 3) if pos in ["RB", "QB"] else 0,
                "Tgt": 3 + (i % 10) if pos in ["WR", "TE", "RB"] else 0,
                "Rec": 2 + (i % 8) if pos in ["WR", "TE", "RB"] else 0,
                "RecYds": 20 + (i % 60) if pos in ["WR", "TE", "RB"] else 0,
                "RecTD": (i % 2) if pos in ["WR", "TE", "RB"] else 0,
                "PassAtt": 20 + (i % 20) if pos == "QB" else 0,
                "PassYds": 150 + (i % 150) if pos == "QB" else 0,
                "PassTD": 1 + (i % 3) if pos == "QB" else 0,
            }
            mock_records.append(record)
        
        # Store in database
        collection = db["player_stats"]
        
        # Upsert records (update if exists, insert if not)
        inserted_count = 0
        for record in mock_records:
            filter_query = {
                "Season": record["Season"],
                "Week": record["Week"],
                "Player": record["Player"]
            }
            
            result = await collection.replace_one(
                filter_query,
                record,
                upsert=True
            )
            
            if result.upserted_id or result.modified_count > 0:
                inserted_count += 1
        
        # Log the ingestion run
        run_log = {
            "season": season,
            "week": week,
            "records_processed": inserted_count,
            "timestamp": datetime.utcnow(),
            "status": "completed"
        }
        
        await db["ingestion_runs"].insert_one(run_log)
        
        return IngestResponse(
            status="completed",
            inserted_or_updated=inserted_count,
            message=f"Successfully processed {inserted_count} records for {season} Week {week}"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")

# Bootstrap endpoint
@app.post("/api/ingest/bootstrap")
async def bootstrap_ingestion():
    try:
        if db is None:
            raise HTTPException(status_code=500, detail="Database not connected")
        
        # Mock bootstrap - just return success
        return {
            "status": "started",
            "run_id": str(uuid4()),
            "message": "Bootstrap ingestion started"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Bootstrap failed: {str(e)}")

# Data aggregation endpoint
@app.get("/api/data/aggregate")
async def get_aggregate_data(
    season: Optional[str] = None,
    week: Optional[str] = None,
    pos: Optional[str] = None,
    team: Optional[str] = None,
    min_fpts: Optional[float] = None,
    max_fpts: Optional[float] = None,
    min_snaps: Optional[int] = None,
    max_snaps: Optional[int] = None,
    limit: Optional[int] = None
):
    try:
        if db is None:
            return {"items": [], "count": 0, "error": "Database not connected"}
        
        # Build query filter
        query_filter = {}
        
        if season:
            query_filter["Season"] = season
        if week:
            query_filter["Week"] = week
        if pos:
            query_filter["Pos"] = pos
        if team:
            query_filter["TEAM"] = team
        if min_fpts is not None:
            query_filter["FPTS"] = {"$gte": min_fpts}
        if max_fpts is not None:
            if "FPTS" in query_filter:
                query_filter["FPTS"]["$lte"] = max_fpts
            else:
                query_filter["FPTS"] = {"$lte": max_fpts}
        if min_snaps is not None:
            query_filter["Snaps"] = {"$gte": min_snaps}
        if max_snaps is not None:
            if "Snaps" in query_filter:
                query_filter["Snaps"]["$lte"] = max_snaps
            else:
                query_filter["Snaps"] = {"$lte": max_snaps}
        
        # Get data from NFLVerse collections
        collection = db["nflverse_box_scores"]
        
        # Get total count
        total_count = await collection.count_documents(query_filter)
        
        # Get items with limit
        cursor = collection.find(query_filter)
        if limit:
            cursor = cursor.limit(limit)
        
        items = []
        async for item in cursor:
            item["_id"] = str(item["_id"])  # Convert ObjectId to string
            items.append(item)
        
        return {
            "items": items,
            "count": total_count,
            "query": query_filter
        }
        
    except Exception as e:
        return {"items": [], "count": 0, "error": str(e)}

# NFLVerse ingestion endpoints
@app.post("/api/nflverse/bootstrap")
async def nflverse_bootstrap():
    """Bootstrap NFLVerse data for multiple seasons"""
    try:
        # Import nfl-data-py functions
        try:
            import nfl_data_py as nfl
        except ImportError:
            raise HTTPException(status_code=500, detail="nfl-data-py not installed")
        
        if db is None:
            raise HTTPException(status_code=500, detail="Database not connected")
        
        # Load multiple seasons of data
        seasons = [2023, 2024, 2025]
        total_box_scores = 0
        total_snap_counts = 0
        
        for season in seasons:
            try:
                # Weekly data
                df_weekly = nfl.import_weekly_data(years=[season])
                box_docs = []
                for _, r in df_weekly.iterrows():
                    doc = {
                        "PlayerID": str(r.get("player_id") or r.get("gsis_id") or ""),
                        "Player": str(r.get("player_name") or r.get("player_display_name") or ""),
                        "Pos": str(r.get("position") or ""),
                        "Season": str(r.get("season") or ""),
                        "Week": str(r.get("week") or ""),
                        "DATE": str(r.get("game_date") or ""),
                        "TEAM": str(r.get("recent_team") or ""),
                        "OPP": str(r.get("opponent_team") or ""),
                        "FPTS": float(r.get("fantasy_points_ppr") or 0),
                        "RushAtt": int(r.get("rush_attempts") or 0),
                        "RushYds": int(r.get("rushing_yards") or 0),
                        "RushTD": int(r.get("rushing_tds") or 0),
                        "Tgt": int(r.get("targets") or 0),
                        "Rec": int(r.get("receptions") or 0),
                        "RecYds": int(r.get("receiving_yards") or 0),
                        "RecTD": int(r.get("receiving_tds") or 0),
                        "PassAtt": int(r.get("attempts") or 0),
                        "PassYds": int(r.get("passing_yards") or 0),
                        "PassTD": int(r.get("passing_tds") or 0),
                        "INT": int(r.get("interceptions") or 0),
                    }
                    box_docs.append(doc)
                
                # Upsert box scores
                if box_docs:
                    collection = db["nflverse_box_scores"]
                    for doc in box_docs:
                        await collection.replace_one(
                            {"Season": doc["Season"], "Week": doc["Week"], "Player": doc["Player"], "TEAM": doc["TEAM"]},
                            doc,
                            upsert=True
                        )
                    total_box_scores += len(box_docs)
                
                # Snap counts
                try:
                    df_snaps = nfl.import_snap_counts(years=[season])
                    snap_docs = []
                    for _, r in df_snaps.iterrows():
                        doc = {
                            "PlayerID": str(r.get("player_id") or ""),
                            "Player": str(r.get("player") or ""),
                            "Season": str(r.get("season") or ""),
                            "Week": str(r.get("week") or ""),
                            "TEAM": str(r.get("team") or ""),
                            "Snaps": int(r.get("offense_snaps") or 0),
                        }
                        snap_docs.append(doc)
                    
                    if snap_docs:
                        collection = db["nflverse_snap_counts"]
                        for doc in snap_docs:
                            await collection.replace_one(
                                {"Season": doc["Season"], "Week": doc["Week"], "PlayerID": doc["PlayerID"], "TEAM": doc["TEAM"]},
                                doc,
                                upsert=True
                            )
                        total_snap_counts += len(snap_docs)
                except Exception as e:
                    print(f"Snap counts failed for {season}: {e}")
                    
            except Exception as e:
                print(f"Season {season} failed: {e}")
                continue
        
        return {
            "status": "ok", 
            "inserted_or_updated": {
                "box_scores": total_box_scores, 
                "snap_counts": total_snap_counts
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Bootstrap failed: {str(e)}")

@app.post("/api/nflverse/load_week")
async def nflverse_load_week(request: dict):
    """Load a single season/week (weekly data + snap counts) into Mongo."""
    try:
        season = request.get("season", 2025)
        week = request.get("week", 1)
        
        # Import nfl-data-py functions
        try:
            import nfl_data_py as nfl
        except ImportError:
            raise HTTPException(status_code=500, detail="nfl-data-py not installed")
        
        if db is None:
            raise HTTPException(status_code=500, detail="Database not connected")
        
        # Weekly data for the specific week
        df_weekly = nfl.import_weekly_data(years=[season])
        df_weekly = df_weekly[(df_weekly["season"] == season) & (df_weekly["week"] == week)]
        
        box_docs = []
        for _, r in df_weekly.iterrows():
            doc = {
                "PlayerID": str(r.get("player_id") or r.get("gsis_id") or ""),
                "Player": str(r.get("player_name") or r.get("player_display_name") or ""),
                "Pos": str(r.get("position") or ""),
                "Season": str(r.get("season") or ""),
                "Week": str(r.get("week") or ""),
                "DATE": str(r.get("game_date") or ""),
                "TEAM": str(r.get("recent_team") or ""),
                "OPP": str(r.get("opponent_team") or ""),
                "FPTS": float(r.get("fantasy_points_ppr") or 0),
                "RushAtt": int(r.get("rush_attempts") or 0),
                "RushYds": int(r.get("rushing_yards") or 0),
                "RushTD": int(r.get("rushing_tds") or 0),
                "Tgt": int(r.get("targets") or 0),
                "Rec": int(r.get("receptions") or 0),
                "RecYds": int(r.get("receiving_yards") or 0),
                "RecTD": int(r.get("receiving_tds") or 0),
                "PassAtt": int(r.get("attempts") or 0),
                "PassYds": int(r.get("passing_yards") or 0),
                "PassTD": int(r.get("passing_tds") or 0),
                "INT": int(r.get("interceptions") or 0),
            }
            box_docs.append(doc)
        
        # Upsert box scores
        c1 = 0
        if box_docs:
            collection = db["nflverse_box_scores"]
            for doc in box_docs:
                await collection.replace_one(
                    {"Season": doc["Season"], "Week": doc["Week"], "Player": doc["Player"], "TEAM": doc["TEAM"]},
                    doc,
                    upsert=True
                )
            c1 = len(box_docs)
        
        # Snap counts for the specific week (if available)
        c2 = 0
        try:
            df_snaps = nfl.import_snap_counts(years=[season])
            df_snaps = df_snaps[(df_snaps["season"] == season) & (df_snaps["week"] == week)]
            
            snap_docs = []
            for _, r in df_snaps.iterrows():
                doc = {
                    "PlayerID": str(r.get("player_id") or ""),
                    "Player": str(r.get("player") or ""),
                    "Season": str(r.get("season") or ""),
                    "Week": str(r.get("week") or ""),
                    "TEAM": str(r.get("team") or ""),
                    "Snaps": int(r.get("offense_snaps") or 0),
                }
                snap_docs.append(doc)
            
            if snap_docs:
                collection = db["nflverse_snap_counts"]
                for doc in snap_docs:
                    await collection.replace_one(
                        {"Season": doc["Season"], "Week": doc["Week"], "PlayerID": doc["PlayerID"], "TEAM": doc["TEAM"]},
                        doc,
                        upsert=True
                    )
                c2 = len(snap_docs)
        except Exception as e:
            print(f"Snap counts failed: {e}")
        
        return {
            "status": "ok", 
            "season": season, 
            "week": week, 
            "inserted_or_updated": {
                "box_scores": c1, 
                "snap_counts": c2
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Load week failed: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)