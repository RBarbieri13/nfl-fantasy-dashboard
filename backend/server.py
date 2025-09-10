from fastapi import FastAPI, HTTPException, Query, Body
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
from typing import Dict, Any, Optional, List
from datetime import datetime
import httpx

# New: DB + nflverse imports
from motor.motor_asyncio import AsyncIOMotorClient
import pandas as pd
try:
    from nfl_data_py import import_weekly_data, import_snap_counts
except Exception:
    import_weekly_data = None
    import_snap_counts = None

load_dotenv()

app = FastAPI(title="Fantasy Football Timeline API")

# CORS configuration
origins = os.getenv("CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Keys and hosts
RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY", "")
FANTASY_HOST = os.getenv("RAPIDAPI_FANTASY_HOST", "tank01-fantasy-stats.p.rapidapi.com")
FANTASY_BASE = f"https://{FANTASY_HOST}"
STATS_HOST = os.getenv("RAPIDAPI_STATS_HOST", "tank01-nfl-live-in-game-real-time-statistics-nfl.p.rapidapi.com")
STATS_BASE = f"https://{STATS_HOST}"

# Database
MONGO_URL = os.getenv("MONGO_URL")
DB_NAME = os.getenv("DB_NAME", "fantasydata")
_mclient: Optional[AsyncIOMotorClient] = None
_db = None

async def get_db():
    global _mclient, _db
    if _mclient is None:
        if not MONGO_URL:
            raise HTTPException(status_code=500, detail="MONGO_URL not configured")
        _mclient = AsyncIOMotorClient(MONGO_URL)
        _db = _mclient[DB_NAME]
        # Indexes for nflverse
        await _db.nflverse_box_scores.create_index([
            ("Season", 1), ("Week", 1), ("PlayerID", 1), ("TEAM", 1)
        ], name="box_idx")
        await _db.nflverse_snap_counts.create_index([
            ("Season", 1), ("Week", 1), ("PlayerID", 1), ("TEAM", 1)
        ], name="snap_idx")
    return _db

# Health
@app.get("/api/")
async def root():
    return {"message": "Timeline API running", "status": "ok", "ts": datetime.utcnow().isoformat()}

# Seasons (static)
@app.get("/api/seasons")
async def get_seasons():
    return {
        "seasons": [
            {"value": "2024-regular", "label": "2024 Regular Season"},
            {"value": "2025-regular", "label": "2025 Regular Season"},
        ]
    }

# Teams (static)
@app.get("/api/teams")
async def get_teams(season: str = "2024-regular"):
    teams = [
        {"id": 1, "city": "Atlanta", "name": "Falcons", "abbreviation": "ATL"},
        {"id": 2, "city": "Buffalo", "name": "Bills", "abbreviation": "BUF"},
        {"id": 3, "city": "Cincinnati", "name": "Bengals", "abbreviation": "CIN"},
        {"id": 4, "city": "Dallas", "name": "Cowboys", "abbreviation": "DAL"},
        {"id": 5, "city": "Denver", "name": "Broncos", "abbreviation": "DEN"},
        {"id": 6, "city": "Detroit", "name": "Lions", "abbreviation": "DET"},
        {"id": 7, "city": "Green Bay", "name": "Packers", "abbreviation": "GB"},
        {"id": 8, "city": "Houston", "name": "Texans", "abbreviation": "HOU"},
        {"id": 9, "city": "Kansas City", "name": "Chiefs", "abbreviation": "KC"},
        {"id": 10, "city": "Los Angeles", "name": "Chargers", "abbreviation": "LAC"},
        {"id": 11, "city": "Los Angeles", "name": "Rams", "abbreviation": "LAR"},
        {"id": 12, "city": "Miami", "name": "Dolphins", "abbreviation": "MIA"},
        {"id": 13, "city": "Minnesota", "name": "Vikings", "abbreviation": "MIN"},
        {"id": 14, "city": "New England", "name": "Patriots", "abbreviation": "NE"},
        {"id": 15, "city": "New Orleans", "name": "Saints", "abbreviation": "NO"},
        {"id": 16, "city": "New York", "name": "Giants", "abbreviation": "NYG"},
        {"id": 17, "city": "New York", "name": "Jets", "abbreviation": "NYJ"},
        {"id": 18, "city": "Philadelphia", "name": "Eagles", "abbreviation": "PHI"},
        {"id": 19, "city": "Pittsburgh", "name": "Steelers", "abbreviation": "PIT"},
        {"id": 20, "city": "San Francisco", "name": "49ers", "abbreviation": "SF"},
        {"id": 21, "city": "Seattle", "name": "Seahawks", "abbreviation": "SEA"},
        {"id": 22, "city": "Tampa Bay", "name": "Buccaneers", "abbreviation": "TB"},
        {"id": 23, "city": "Tennessee", "name": "Titans", "abbreviation": "TEN"},
        {"id": 24, "city": "Washington", "name": "Commanders", "abbreviation": "WAS"},
    ]
    teams.sort(key=lambda x: x.get("abbreviation", ""))
    return {"teams": teams}

# Timeline mock (kept for UI)
@app.get("/api/timeline")
async def get_team_timeline(
    team: str = Query(..., description="Team abbreviation (e.g., ATL)"),
    center_week: int = Query(16, description="Center week for timeline"),
    season: str = Query("2024-regular", description="Season"),
):
    return {
        "team": team,
        "season": season,
        "centerWeek": center_week,
        "weeks": [center_week],
        "timeline": {f"week_{center_week}": get_mock_week_data(team, center_week)},
    }

# Week matchups mock
@app.get("/api/week-matchups")
async def get_week_matchups(
    team: str = Query(..., description="Team abbreviation"),
    season: str = Query("2024-regular", description="Season"),
):
    matchups: Dict[int, Dict] = {}
    opponents = ["BUF", "MIA", "NYJ", "CIN", "BAL", "CLE", "PIT", "HOU", "IND", "TEN", "JAX", "KC", "LAC", "LV", "DEN"]
    for week in range(1, 19):
        import random
        opponent = random.choice([o for o in opponents if o != team])
        is_home = random.choice([True, False])
        times = ["Sun 1:00 PM", "Sun 4:05 PM", "Sun 8:20 PM", "Mon 8:15 PM", "Thu 8:15 PM"]
        game_time = random.choice(times)
        total = round(random.uniform(42.5, 52.5) * 2) / 2
        matchups[week] = {
            "opponent": f"{'vs' if is_home else '@'} {opponent}",
            "time": game_time,
            "total": total,
            "isHome": is_home,
        }
    return {"team": team, "season": season, "matchups": matchups}

# ---------------- NFLVERSE INGESTION ----------------

def _norm_str(x):
    return str(x) if x is not None else None

def _num(x):
    try:
        return float(x)
    except Exception:
        return None

async def upsert_many(col, docs: List[Dict[str, Any]], keys: List[str]):
    if not docs:
        return 0
    for d in docs:
        filt = {k: d.get(k) for k in keys}
        d.setdefault("createdAt", datetime.utcnow().isoformat())
        d["updatedAt"] = datetime.utcnow().isoformat()
        await col.update_one(filt, {"$set": d}, upsert=True)
    return len(docs)

@app.post("/api/nflverse/bootstrap")
async def nflverse_bootstrap():
    """Import 2024 all weeks + 2025 week 1 (weekly data + snap counts) into Mongo."""
    if import_weekly_data is None:
        raise HTTPException(status_code=500, detail="nfl-data-py not installed")
    db = await get_db()
    # Weekly data
    df_weekly: pd.DataFrame = import_weekly_data(years=[2024, 2025])
    # Keep only 2025 week 1 for 2025
    df_weekly = df_weekly[(df_weekly["season"].isin([2024, 2025])) & (~((df_weekly["season"] == 2025) & (df_weekly["week"] != 1)))]

    box_docs: List[Dict[str, Any]] = []
    for _, r in df_weekly.iterrows():
        doc = {
            "PlayerID": _norm_str(r.get("player_id") or r.get("gsis_id") or r.get("p_id")),
            "Player": _norm_str(r.get("player_name") or r.get("player_display_name") or r.get("name")),
            "Pos": _norm_str(r.get("position") or r.get("pos")),
            "Season": _norm_str(r.get("season")),
            "Week": _norm_str(r.get("week")),
            "DATE": _norm_str(r.get("game_date") or r.get("gameday") or r.get("game_date_time")),
            "TEAM": _norm_str(r.get("recent_team") or r.get("team") or r.get("team_abbr")),
            "OPP": _norm_str(r.get("opponent_team") or r.get("opponent") or r.get("opp_team")),
            "FPTS": _num(r.get("fantasy_points_ppr") or r.get("fantasy_points")),
            "Snaps": None,  # will be enriched from snap counts
            "RushAtt": _num(r.get("rush_attempts")),
            "RushYds": _num(r.get("rushing_yards") or r.get("rush_yards")),
            "RushTD": _num(r.get("rushing_tds")),
            "Tgt": _num(r.get("targets")),
            "Rec": _num(r.get("receptions")),
            "RecYds": _num(r.get("receiving_yards")),
            "RecTD": _num(r.get("receiving_tds")),
            "PassAtt": _num(r.get("attempts") or r.get("passing_attempts")),
            "PassYds": _num(r.get("passing_yards")),
            "PassTD": _num(r.get("passing_tds")),
            "INT": _num(r.get("interceptions")),
        }
        box_docs.append(doc)
    c1 = await upsert_many(db.nflverse_box_scores, box_docs, ["Season", "Week", "Player", "TEAM"])  # uniqueness relaxed

    # Snap counts
    if import_snap_counts is not None:
        df_snaps: pd.DataFrame = import_snap_counts(years=[2024, 2025])
        df_snaps = df_snaps[(df_snaps["season"].isin([2024, 2025])) & (~((df_snaps["season"] == 2025) & (df_snaps["week"] != 1)))]
        snap_docs: List[Dict[str, Any]] = []
        for _, r in df_snaps.iterrows():
            snap_docs.append({
                "PlayerID": _norm_str(r.get("player_id") or r.get("gsis_id") or r.get("p_id")),
                "Player": _norm_str(r.get("player")) or _norm_str(r.get("player_name")),
                "Season": _norm_str(r.get("season")),
                "Week": _norm_str(r.get("week")),
                "TEAM": _norm_str(r.get("team")) or _norm_str(r.get("team_abbr")),
                "Snaps": _num(r.get("offense_snaps") or r.get("offense_pct")),  # use count if available
            })
        c2 = await upsert_many(db.nflverse_snap_counts, snap_docs, ["Season", "Week", "PlayerID", "TEAM"])
    else:
        c2 = 0

    return {"status": "ok", "inserted_or_updated": {"box_scores": c1, "snap_counts": c2}}

# ---------------- Tank01 minimal endpoints kept for fallback ----------------

def _stats_headers() -> Dict[str, str]:
    if not RAPIDAPI_KEY:
        raise HTTPException(status_code=500, detail="RAPIDAPI_KEY not configured on server")
    return {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": STATS_HOST,
        "Accept": "application/json",
    }

async def _stats_get_try(endpoints: List[str], params: Optional[Dict[str, Any]] = None) -> Any:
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

@app.get("/api/nfl/games-by-date")
async def nfl_games_by_date(game_date: str = Query(..., description="YYYYMMDD")):
    data = await _stats_get_try([
        "getNFLGamesForDate",
        "getNFLGamesByDate",
        "getNFLGames",
    ], {"gameDate": game_date})
    return {"success": True, "game_date": game_date, "data": data.get("body", data)}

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

# ---------------- Aggregation ----------------
@app.get("/api/data/aggregate")
async def data_aggregate(
    season: Optional[str] = Query(None),
    week: Optional[str] = Query(None),
    pos: Optional[str] = Query(None),
    team: Optional[str] = Query(None),
    min_fpts: Optional[float] = Query(None),
    max_fpts: Optional[float] = Query(None),
    min_snaps: Optional[float] = Query(None),
    max_snaps: Optional[float] = Query(None),
    limit: int = 500,
    page: int = 1,
):
    # Prefer DB (nflverse) if available; otherwise fallback to Tank01 aggregator cache
    db = await get_db()
    q: Dict[str, Any] = {}
    if season:
        q["Season"] = str(season)
    if week:
        q["Week"] = str(week)
    if team:
        q["TEAM"] = team
    if pos:
        q["Pos"] = pos

    # Project minimal fields
    cur = db.nflverse_box_scores.find(q).skip((page - 1) * limit).limit(limit)
    items: List[Dict[str, Any]] = [r async for r in cur]
    # Count
    total = await db.nflverse_box_scores.count_documents(q)

    # Enrich with snaps if present
    for r in items:
        key = {
            "Season": r.get("Season"),
            "Week": r.get("Week"),
            "PlayerID": r.get("PlayerID"),
            "TEAM": r.get("TEAM"),
        }
        snap = await db.nflverse_snap_counts.find_one(key)
        if snap and snap.get("Snaps") is not None:
            r["Snaps"] = snap.get("Snaps")
        # Remove Mongo _id for clean JSON
        if "_id" in r:
            r["_id"] = str(r["_id"])  # keep as string if needed by UI

    return {"items": items, "count": total, "season": season, "week": week}

# ---------------- Helpers ----------------

def get_mock_week_data(team: str, week: int) -> dict:
    import random
    opponents = [
        "BUF","MIA","NYJ","CIN","BAL","CLE","PIT","HOU","IND","TEN","JAX","KC","LAC","LV","DEN"
    ]
    opponent = random.choice([o for o in opponents if o != team])
    is_home = random.choice([True, False])
    def fp(a,b):
        return round(random.uniform(a,b),2)
    def qb(name):
        return {"name": name, "position": "QB", "team": team, "opponent": opponent, "isHome": is_home,
                "passing": {"attempts": random.randint(25,45), "completions": random.randint(15,35), "yards": random.randint(180,380), "touchdowns": random.randint(0,4)},
                "rushing": {"attempts": random.randint(1,6), "yards": random.randint(-3,30), "touchdowns": random.randint(0,1)},
                "receiving": {"targets":0, "receptions":0, "yards":0, "touchdowns":0},
                "fantasyPoints": fp(12,30)}
    def rb(name):
        return {"name": name, "position": "RB", "team": team, "opponent": opponent, "isHome": is_home,
                "passing": {"attempts":0,"completions":0,"yards":0,"touchdowns":0},
                "rushing": {"attempts": random.randint(10,24), "yards": random.randint(35,140), "touchdowns": random.randint(0,2)},
                "receiving": {"targets": random.randint(2,7), "receptions": random.randint(1,6), "yards": random.randint(5,55), "touchdowns": random.randint(0,1)},
                "fantasyPoints": fp(6,24)}
    def wr(name):
        return {"name": name, "position": "WR", "team": team, "opponent": opponent, "isHome": is_home,
                "passing": {"attempts":0,"completions":0,"yards":0,"touchdowns":0},
                "rushing": {"attempts": random.randint(0,2), "yards": random.randint(-2,12), "touchdowns": random.randint(0,1)},
                "receiving": {"targets": random.randint(4,12), "receptions": random.randint(2,8), "yards": random.randint(28,130), "touchdowns": random.randint(0,2)},
                "fantasyPoints": fp(5,28)}
    def te(name):
        return {"name": name, "position": "TE", "team": team, "opponent": opponent, "isHome": is_home,
                "passing": {"attempts":0,"completions":0,"yards":0,"touchdowns":0},
                "rushing": {"attempts":0, "yards":0, "touchdowns":0},
                "receiving": {"targets": random.randint(3,9), "receptions": random.randint(2,7), "yards": random.randint(12,82), "touchdowns": random.randint(0,2)},
                "fantasyPoints": fp(4,18)}
    return {"week": week, "players": {"QB": [qb(f"{team} QB1")], "RB": [rb(f"{team} RB1"), rb(f"{team} RB2")], "WR": [wr(f"{team} WR1"), wr(f"{team} WR2"), wr(f"{team} WR3")], "TE": [te(f"{team} TE1"), te(f"{team} TE2")]}}