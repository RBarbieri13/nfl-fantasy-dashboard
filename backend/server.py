#!/usr/bin/env python3
"""
Minimal FastAPI server for Fantasy Football Draft Prep
This is a backup/minimal version to restore basic functionality
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
import os
import json
from datetime import datetime
import asyncio
from uuid import uuid4
import requests
import httpx
from pymongo import MongoClient
from motor.motor_asyncio import AsyncIOMotorClient
import uvicorn
from fastapi import Query

# Environment variables
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "test_database")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*")

# Tank01 RapidAPI Configuration
RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY", "")
# Tank01 NFL Fantasy Stats API host (may not have all endpoints we need)
FANTASY_HOST = os.getenv("RAPIDAPI_FANTASY_HOST", "tank01-fantasy-stats.p.rapidapi.com")
FANTASY_BASE = f"https://{FANTASY_HOST}"
# Tank01 NFL Live In-Game Stats host (used for games/box scores)
STATS_HOST = os.getenv("RAPIDAPI_STATS_HOST", "tank01-nfl-live-in-game-real-time-statistics-nfl.p.rapidapi.com")
STATS_BASE = f"https://{STATS_HOST}"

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

# Tank01 API Helper Functions
def _stats_headers() -> Dict[str, str]:
    if not RAPIDAPI_KEY:
        raise HTTPException(status_code=500, detail="RAPIDAPI_KEY not configured on server")
    return {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": STATS_HOST,
        "Accept": "application/json",
    }

async def _stats_get_try(endpoints: list[str], params: Optional[Dict[str, Any]] = None) -> Any:
    """Try multiple endpoint names on the STATS host until one succeeds (status < 400)."""
    headers = _stats_headers()
    async with httpx.AsyncClient(timeout=30) as client:
        last_error = None
        for ep in endpoints:
            url = f"{STATS_BASE}/{ep}"
            try:
                resp = await client.get(url, headers=headers, params=params or {})
                if resp.status_code < 400:
                    return resp.json()
                last_error = (resp.status_code, resp.text)
            except Exception as e:
                last_error = (500, str(e))
        if last_error:
            code, msg = last_error
            raise HTTPException(status_code=code, detail=msg)
        raise HTTPException(status_code=500, detail="All endpoints failed")

# Pydantic models
class IngestRequest(BaseModel):
    season: int
    week: int

class IngestResponse(BaseModel):
    status: str
    inserted_or_updated: int = 0
    message: str = ""

# Root endpoint
@app.get("/")
async def root():
    return {"message": "Fantasy Football Draft Prep API", "status": "running"}

# Teams endpoint
@app.get("/teams")
async def get_teams():
    teams = [
        "ATL", "BUF", "CAR", "CHI", "CIN", "CLE", "DAL", "DEN", "DET", "GB",
        "HOU", "IND", "JAX", "KC", "LV", "LAC", "LAR", "MIA", "MIN", "NE",
        "NO", "NYG", "NYJ", "PHI", "PIT", "SF", "SEA", "TB", "TEN", "WAS", "ARI", "BAL"
    ]
    return {"teams": teams}

# Seasons endpoint
@app.get("/seasons")
async def get_seasons():
    return {"seasons": [2024, 2025]}

# Timeline endpoint (mock)
@app.get("/timeline")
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
@app.get("/ingest/status")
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
@app.post("/ingest/run")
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
@app.post("/ingest/bootstrap")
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

# Tank01 NFL API Endpoints

# Games by date (try likely endpoint names)
@app.get("/nfl/games-by-date")
async def nfl_games_by_date(game_date: str = Query(..., description="YYYYMMDD")):
    data = await _stats_get_try([
        "getNFLGamesForDate",
        "getNFLGamesByDate", 
        "getNFLGames",
    ], {"gameDate": game_date})
    return {"success": True, "game_date": game_date, "data": data.get("body", data)}

# Box score for a game (try likely endpoint names)
@app.get("/nfl/boxscore")
async def nfl_boxscore(game_id: str = Query(..., description="AWY@HOME_YYYYMMDD"), fantasy_points: bool = Query(True)):
    params = {"gameID": game_id}
    if fantasy_points:
        params["fantasyPoints"] = "true"
    data = await _stats_get_try([
        "getNFLBoxScore",
        "getNFLGameBoxScore",
        "getNFLBoxscores",
    ], params)
    return {"success": True, "game_id": game_id, "data": data.get("body", data)}

# Data aggregation endpoint
@app.get("/data/aggregate")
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
        
        # Get data from database
        collection = db["player_stats"]
        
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

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)