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

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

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

# Tank01 NFL API Endpoints

# Games by date (try likely endpoint names)
@app.get("/api/nfl/games-by-date")
async def nfl_games_by_date(game_date: str = Query(..., description="YYYYMMDD")):
    data = await _stats_get_try([
        "getNFLGamesForDate",
        "getNFLGamesByDate", 
        "getNFLGames",
    ], {"gameDate": game_date})
    return {"success": True, "game_date": game_date, "data": data.get("body", data)}

# Box score for a game (try likely endpoint names)
@app.get("/api/nfl/boxscore")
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
    # Only support 2024 Week 1 initial flow unless provided
    s = int(season) if season else 2024
    w = int(week) if week else 1

    # Map week to known 2024 dates (Week 1)
    week_dates = {
        1: ["20240908"],
    }

    # simple in-memory cache per process
    cache_key = f"{s}-{w}"
    if not hasattr(get_aggregate_data, "_cache"):
        setattr(get_aggregate_data, "_cache", {})
    _cache = getattr(get_aggregate_data, "_cache")
    if cache_key in _cache:
        cached = _cache[cache_key]
        return {"items": cached, "count": len(cached), "season": s, "week": w}

    items = []
    dates = week_dates.get(w, [])
    for d in dates:
        try:
            games_resp = await nfl_games_by_date(d)  # type: ignore
            games = games_resp.get("data", []) if isinstance(games_resp, dict) else []
        except Exception:
            games = []
        # Extract gameIDs + team abbreviations
        game_infos = []
        for g in games:
            gid = g.get("gameID") or g.get("gameId") or g.get("game")
            away = g.get("away") or g.get("awayTeam") or g.get("awayAbv")
            home = g.get("home") or g.get("homeTeam") or g.get("homeAbv")
            if not gid and away and home:
                gid = f"{away}@{home}_{d}"
            if gid:
                game_infos.append({"gid": gid, "away": away, "home": home})
        # Fetch box scores and normalize per-player rows
        for info in game_infos:
            gid = info["gid"]
            try:
                bs = await nfl_boxscore(gid)  # type: ignore
                body = bs.get("data", {}) if isinstance(bs, dict) else {}
                # Helper to parse number
                def fnum(x):
                    try:
                        return float(str(x).replace(",", ""))
                    except:
                        return None
                normalized_rows = []
                # Case A: Tank01 box has 'teams' list
                if isinstance(body, dict) and isinstance(body.get("teams"), list):
                    for team_block in body.get("teams", []):
                        team_abv = team_block.get("teamTricode") or team_block.get("teamAbv") or team_block.get("team")
                        # Determine opponent by comparing to known home/away
                        opp = info.get("home") if team_abv == info.get("away") else (info.get("away") if team_abv == info.get("home") else None)
                        for p in team_block.get("players", []) or []:
                            name = p.get("playerName") or p.get("fullName") or p.get("name") or ( ((p.get("firstName") or "") + " " + (p.get("lastName") or "")).strip() or None )
                            pos = p.get("position") or p.get("pos") or p.get("Pos")
                            row = {
                                "Player": name,
                                "Pos": pos,
                                "Season": str(s),
                                "Week": str(w),
                                "DATE": f"{d[:4]}-{d[4:6]}-{d[6:8]}",
                                "TEAM": team_abv,
                                "OPP": opp,
                                "FPTS": fnum(p.get("fantasyPoints") or p.get("FPTS") or p.get("fpts")),
                                "Snaps": fnum(p.get("snaps") or p.get("SnapCount") or p.get("Snaps") or p.get("snapCount")),
                                "RushAtt": fnum(p.get("rushAttempts") or p.get("rushAtt") or p.get("RushAtt")),
                                "RushYds": fnum(p.get("rushYards") or p.get("rushYds") or p.get("RushYds")),
                                "RushTD": fnum(p.get("rushTD") or p.get("rushingTD")),
                                "Tgt": fnum(p.get("targets") or p.get("tgt") or p.get("Tgt")),
                                "Rec": fnum(p.get("receptions") or p.get("rec") or p.get("Rec")),
                                "RecYds": fnum(p.get("recYards") or p.get("recYds") or p.get("RecYds")),
                                "RecTD": fnum(p.get("recTD") or p.get("receivingTD") or p.get("ReceivingTD")),
                                "PassAtt": fnum(p.get("passAttempts") or p.get("passAtt") or p.get("attempts") or p.get("PassAtt")),
                                "PassYds": fnum(p.get("passYards") or p.get("passYds") or p.get("PassYds")),
                                "PassTD": fnum(p.get("passTD") or p.get("passingTD") or p.get("PassTD")),
                                "INT": fnum(p.get("interceptions") or p.get("INT") or p.get("int")),
                            }
                            if row["Player"] and row["TEAM"]:
                                normalized_rows.append(row)
                # Case B: 'playerStats' dict keyed by playerID
                elif isinstance(body, dict) and isinstance(body.get("playerStats"), dict):
                    for pid, p in body.get("playerStats", {}).items():
                        name = p.get("playerName") or p.get("fullName") or p.get("name") or p.get("longName") or ( ((p.get("firstName") or "") + " " + (p.get("lastName") or "")).strip() or None )
                        pos = p.get("position") or p.get("pos") or p.get("Pos")
                        team_abv = p.get("teamTricode") or p.get("teamAbv") or p.get("team") or info.get("home")  # fallback
                        # derive opp via info
                        opp = info.get("home") if team_abv == info.get("away") else (info.get("away") if team_abv == info.get("home") else None)
                        row = {
                            "Player": name,
                            "Pos": pos,
                            "Season": str(s),
                            "Week": str(w),
                            "DATE": f"{d[:4]}-{d[4:6]}-{d[6:8]}",
                            "TEAM": team_abv,
                            "OPP": opp,
                            "FPTS": fnum(p.get("fantasyPoints") or p.get("FPTS") or p.get("fpts") or (p.get("fantasyPointsDefault", {}).get("PPR") if isinstance(p.get("fantasyPointsDefault"), dict) else None)),
                            "Snaps": fnum(p.get("snaps") or p.get("SnapCount") or p.get("Snaps") or p.get("snapCount")),
                            "RushAtt": fnum(p.get("rushAttempts") or p.get("rushAtt") or p.get("RushAtt")),
                            "RushYds": fnum(p.get("rushYards") or p.get("rushYds") or p.get("RushYds")),
                            "RushTD": fnum(p.get("rushTD") or p.get("rushingTD")),
                            "Tgt": fnum(p.get("targets") or p.get("tgt") or p.get("Tgt")),
                            "Rec": fnum(p.get("receptions") or p.get("rec") or p.get("Rec")),
                            "RecYds": fnum(p.get("recYards") or p.get("recYds") or p.get("RecYds")),
                            "RecTD": fnum(p.get("recTD") or p.get("receivingTD") or p.get("ReceivingTD")),
                            "PassAtt": fnum(p.get("passAttempts") or p.get("passAtt") or p.get("attempts") or p.get("PassAtt")),
                            "PassYds": fnum(p.get("passYards") or p.get("passYds") or p.get("PassYds")),
                            "PassTD": fnum(p.get("passTD") or p.get("passingTD") or p.get("PassTD")),
                            "INT": fnum(p.get("interceptions") or p.get("INT") or p.get("int")),
                        }
                        if row["Player"] and row["TEAM"]:
                            normalized_rows.append(row)
                # Case C: 'home'/'away' as before
                else:
                    home_block = body.get("home", {}) if isinstance(body, dict) else {}
                    away_block = body.get("away", {}) if isinstance(body, dict) else {}
                    home_abv = home_block.get("teamAbv") or info.get("home")
                    away_abv = away_block.get("teamAbv") or info.get("away")
                    for side, opp in [("home", away_abv), ("away", home_abv)]:
                        block = home_block if side == "home" else away_block
                        roster = block.get("players") or block.get("roster") or []
                        for p in (roster or []):
                            name = p.get("fullName") or p.get("name") or ( ((p.get("firstName") or "") + " " + (p.get("lastName") or "")).strip() or None )
                            pos = p.get("pos") or p.get("position") or p.get("Pos")
                            team_abv = home_abv if side == "home" else away_abv
                            row = {
                                "Player": name,
                                "Pos": pos,
                                "Season": str(s),
                                "Week": str(w),
                                "DATE": f"{d[:4]}-{d[4:6]}-{d[6:8]}",
                                "TEAM": team_abv,
                                "OPP": opp,
                                "FPTS": fnum(p.get("fantasyPoints") or p.get("FPTS") or p.get("fpts")),
                                "Snaps": fnum(p.get("snaps") or p.get("SnapCount") or p.get("Snaps") or p.get("snapCount")),
                                "RushAtt": fnum(p.get("rushAtt") or p.get("rushingAttempts") or p.get("RushAtt")),
                                "RushYds": fnum(p.get("rushYds") or p.get("rushingYds") or p.get("rushingYards") or p.get("RushYds")),
                                "RushTD": fnum(p.get("rushTD") or p.get("rushingTD") or p.get("RushingTD") or p.get("RushTD")),
                                "Tgt": fnum(p.get("targets") or p.get("tgt") or p.get("Tgt")),
                                "Rec": fnum(p.get("receptions") or p.get("rec") or p.get("Rec")),
                                "RecYds": fnum(p.get("recYds") or p.get("receivingYds") or p.get("receivingYards") or p.get("RecYds")),
                                "RecTD": fnum(p.get("recTD") or p.get("receivingTD") or p.get("ReceivingTD")),
                                "PassAtt": fnum(p.get("passAtt") or p.get("passingAttempts") or p.get("attempts") or p.get("PassAtt")),
                                "PassYds": fnum(p.get("passYds") or p.get("passingYds") or p.get("passingYards") or p.get("PassYds")),
                                "PassTD": fnum(p.get("passTD") or p.get("passingTD") or p.get("PassTD")),
                                "INT": fnum(p.get("interceptions") or p.get("INT") or p.get("int")),
                            }
                            if row["Player"] and row["TEAM"]:
                                normalized_rows.append(row)
                items.extend(normalized_rows)
            except Exception:
                continue

    # Apply very light filtering if keys exist
    def to_num(x):
        try:
            return float(str(x).replace(",", ""))
        except:
            return None

    filtered = []
    for r in items:
        if pos and str(r.get("pos") or r.get("position") or r.get("Pos") or "").upper() != pos.upper():
            continue
        if team and str(r.get("team") or r.get("teamAbv") or r.get("TEAM") or r.get("teamAbv2") or "").upper() != team.upper():
            continue
        fpts = to_num(r.get("fantasyPoints") or r.get("FPTS") or r.get("fpts"))
        snaps = to_num(r.get("snaps") or r.get("SnapCount") or r.get("Snaps") or r.get("snapCount"))
        if min_fpts is not None and (fpts is not None) and (fpts < min_fpts):
            continue
        if max_fpts is not None and (fpts is not None) and (fpts > max_fpts):
            continue
        if min_snaps is not None and (snaps is not None) and (snaps < min_snaps):
            continue
        if max_snaps is not None and (snaps is not None) and (snaps > max_snaps):
            continue
        filtered.append(r)

    # Apply limit
    page_items = filtered[:limit] if limit else filtered

    return {"items": page_items, "count": len(filtered), "season": s, "week": w}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)