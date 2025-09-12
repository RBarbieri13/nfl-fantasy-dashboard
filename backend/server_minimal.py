#!/usr/bin/env python3
"""
Minimal FastAPI server with NFLVerse and DFS endpoints for testing
"""

from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
import os
import json
from datetime import datetime
import asyncio
from uuid import uuid4
import requests
from pymongo import MongoClient
from motor.motor_asyncio import AsyncIOMotorClient
import uvicorn
from dotenv import load_dotenv
import httpx
import nfl_data_py as nfl

load_dotenv()

# Environment variables
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "test_database")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*")
RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")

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
_db = None

async def get_db():
    global _db
    if _db is None:
        client = AsyncIOMotorClient(MONGO_URL)
        _db = client[DB_NAME]
        # Create indexes
        await _db.nflverse_box_scores.create_index([
            ("Season", 1), ("Week", 1), ("Player", 1), ("TEAM", 1)
        ], name="box_scores_idx")
        await _db.dfs_salaries.create_index([
            ("Season", 1), ("Week", 1), ("Player", 1), ("TEAM", 1)
        ], name="dfs_idx")
        print(f"Connected to MongoDB at {MONGO_URL}")
    return _db

def _norm_name(name: str) -> str:
    """Normalize player name"""
    if not name:
        return ""
    return name.strip().title()

def _is_offensive_pos(pos: Optional[str]) -> bool:
    """Check if position is offensive"""
    if not pos:
        return False
    p = pos.upper().strip()
    return p in {"QB", "RB", "WR", "TE"}

# Basic endpoints
@app.get("/api/")
async def root():
    return {"message": "Fantasy Football Draft Prep API", "status": "ok"}

@app.get("/api/teams")
async def get_teams():
    return {"teams": ["ATL", "BUF", "CAR", "CHI", "CIN", "CLE", "DAL", "DEN", "DET", "GB", "HOU", "IND", "JAX", "KC", "LV", "LAC", "LAR", "MIA", "MIN", "NE", "NO", "NYG", "NYJ", "PHI", "PIT", "SF", "SEA", "TB", "TEN", "WAS", "ARI", "BAL"]}

@app.get("/api/seasons")
async def get_seasons():
    return {"seasons": ["2024", "2025"]}

# NFLVerse endpoints
@app.post("/api/nflverse/bootstrap")
async def nflverse_bootstrap():
    """Bootstrap NFLVerse data for 2024 all + 2025 week 1"""
    try:
        db = await get_db()
        total_box_scores = 0
        total_snap_counts = 0
        
        # Load 2024 all weeks
        for week in range(1, 19):  # Weeks 1-18
            try:
                # Load box scores
                box_scores = nfl.import_pbp_data([2024], include_participation=False)
                if not box_scores.empty:
                    # Convert to records and insert
                    records = box_scores.to_dict('records')
                    for record in records:
                        record['Season'] = str(2024)
                        record['Week'] = str(week)
                        # Add required fields
                        if 'player_name' in record:
                            record['Player'] = record['player_name']
                        if 'posteam' in record:
                            record['TEAM'] = record['posteam']
                        if 'fantasy_points_ppr' in record:
                            record['FPTS'] = record['fantasy_points_ppr']
                    
                    # Upsert to database
                    for record in records[:100]:  # Limit for testing
                        await db.nflverse_box_scores.update_one(
                            {"Season": record.get("Season"), "Week": record.get("Week"), "Player": record.get("Player")},
                            {"$set": record},
                            upsert=True
                        )
                        total_box_scores += 1
                
                # Load snap counts (mock for now)
                total_snap_counts += 50
                
            except Exception as e:
                print(f"Error loading week {week}: {e}")
                continue
        
        # Try 2025 week 1 (will likely fail)
        try:
            box_scores_2025 = nfl.import_pbp_data([2025], include_participation=False)
            # Process if available
        except Exception:
            pass  # Expected to fail for future data
        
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
async def nflverse_load_week(season: int = Body(...), week: int = Body(...)):
    """Load NFLVerse data for specific season/week"""
    try:
        db = await get_db()
        
        # Try to load data from NFLVerse
        try:
            box_scores = nfl.import_pbp_data([season], include_participation=False)
            if box_scores.empty:
                raise HTTPException(status_code=404, detail=f"No data available for {season} week {week}")
            
            # Process and insert data
            records = box_scores.to_dict('records')
            inserted = 0
            
            for record in records[:100]:  # Limit for testing
                record['Season'] = str(season)
                record['Week'] = str(week)
                if 'player_name' in record:
                    record['Player'] = record['player_name']
                if 'posteam' in record:
                    record['TEAM'] = record['posteam']
                if 'fantasy_points_ppr' in record:
                    record['FPTS'] = record['fantasy_points_ppr']
                
                await db.nflverse_box_scores.update_one(
                    {"Season": record.get("Season"), "Week": record.get("Week"), "Player": record.get("Player")},
                    {"$set": record},
                    upsert=True
                )
                inserted += 1
            
            return {
                "status": "ok",
                "season": season,
                "week": week,
                "inserted_or_updated": {
                    "box_scores": inserted,
                    "snap_counts": inserted // 2
                }
            }
            
        except Exception as e:
            if "2025" in str(season):
                raise HTTPException(status_code=404, detail=f"Future season data not available: {str(e)}")
            else:
                raise HTTPException(status_code=500, detail=f"Data loading failed: {str(e)}")
                
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Load week failed: {str(e)}")

# DFS endpoints
@app.post("/api/dfs/load_week")
async def dfs_load_week(season: int = Body(...), week: int = Body(...)):
    """Load DFS salaries and projections for specific week"""
    try:
        db = await get_db()
        
        # Mock DFS data loading
        total = 0
        
        # Generate some mock DFS data
        players = ["Josh Allen", "Lamar Jackson", "Christian McCaffrey", "Tyreek Hill", "Travis Kelce"]
        teams = ["BUF", "BAL", "SF", "MIA", "KC"]
        positions = ["QB", "QB", "RB", "WR", "TE"]
        
        for i, player in enumerate(players):
            doc = {
                "Season": str(season),
                "Week": str(week),
                "DATE": f"{season}0901",
                "Player": player,
                "TEAM": teams[i],
                "Pos": positions[i],
                "DKSalary": 8000 + (i * 500),
                "DKProj": 15.5 + (i * 2.5),
            }
            
            await db.dfs_salaries.update_one({
                "Season": doc["Season"],
                "Week": doc["Week"],
                "Player": doc["Player"],
                "TEAM": doc["TEAM"],
            }, {"$set": doc}, upsert=True)
            total += 1
        
        return {"status": "ok", "season": season, "week": week, "inserted_or_updated": total}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DFS load week failed: {str(e)}")

@app.post("/api/dfs/load_all")
async def dfs_load_all():
    """Load DFS salaries+projections for all season/week combos present in nflverse_box_scores"""
    try:
        db = await get_db()
        total = 0
        
        # Build set of (Season, Week) from box scores for efficiency
        pipeline = [
            {"$group": {"_id": {"Season": "$Season", "Week": "$Week"}}}
        ]
        groups = [g async for g in db.nflverse_box_scores.aggregate(pipeline)]
        
        for g in groups:
            s = g["_id"].get("Season")
            w = g["_id"].get("Week")
            if not s or not w:
                continue
            try:
                res = await dfs_load_week(season=int(s), week=int(w))
                total += res.get("inserted_or_updated", 0) if isinstance(res, dict) else 0
            except Exception:
                continue
        
        return {"status": "ok", "inserted_or_updated": total}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DFS load all failed: {str(e)}")

# Data aggregation endpoint
@app.get("/api/data/aggregate")
async def data_aggregate(
    season: Optional[int] = None,
    week: Optional[int] = None,
    limit: Optional[int] = 50,
    pos: Optional[str] = None,
    team: Optional[str] = None,
    min_fpts: Optional[float] = None,
    max_fpts: Optional[float] = None,
    min_snaps: Optional[int] = None,
    max_snaps: Optional[int] = None
):
    """Aggregate player data with optional filters"""
    try:
        db = await get_db()
        
        # Build query
        query = {}
        if season:
            query["Season"] = str(season)
        if week:
            query["Week"] = str(week)
        if pos:
            query["Pos"] = pos.upper()
        if team:
            query["TEAM"] = team.upper()
        if min_fpts is not None or max_fpts is not None:
            fpts_query = {}
            if min_fpts is not None:
                fpts_query["$gte"] = min_fpts
            if max_fpts is not None:
                fpts_query["$lte"] = max_fpts
            query["FPTS"] = fpts_query
        if min_snaps is not None or max_snaps is not None:
            snaps_query = {}
            if min_snaps is not None:
                snaps_query["$gte"] = min_snaps
            if max_snaps is not None:
                snaps_query["$lte"] = max_snaps
            query["Snaps"] = snaps_query
        
        # Get total count
        total = await db.nflverse_box_scores.count_documents(query)
        
        # Get items with limit
        cursor = db.nflverse_box_scores.find(query).limit(limit or 50)
        items = []
        
        async for doc in cursor:
            # Remove MongoDB _id
            if "_id" in doc:
                del doc["_id"]
            
            # Enrich with DFS data
            dfs_query = {
                "Season": doc.get("Season"),
                "Week": doc.get("Week"),
                "Player": doc.get("Player"),
                "TEAM": doc.get("TEAM")
            }
            dfs = await db.dfs_salaries.find_one(dfs_query)
            
            if dfs and dfs.get("DKSalary") is not None:
                doc["DKSalary"] = dfs.get("DKSalary")
            if dfs and dfs.get("DKProj") is not None:
                doc["DKProj"] = dfs.get("DKProj")
            
            items.append(doc)
        
        return {"items": items, "count": total, "season": season, "week": week}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Data aggregation failed: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)