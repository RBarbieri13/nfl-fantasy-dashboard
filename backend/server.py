from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
from typing import Dict
from datetime import datetime
import httpx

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

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY", "")
RAPIDAPI_HOST = "tank01-nfl-live-in-game-real-time-statistics-nfl.p.rapidapi.com"
RAPIDAPI_BASE = f"https://{RAPIDAPI_HOST}"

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

# Odds proxy (Tank01 via RapidAPI) — returns raw JSON body
@app.get("/api/odds")
async def get_odds(game_date: str | None = Query(None, description="YYYYMMDD"), game_id: str | None = Query(None)):
    if not RAPIDAPI_KEY:
        raise HTTPException(status_code=500, detail="RAPIDAPI_KEY not configured on server")
    if not game_date and not game_id:
        raise HTTPException(status_code=400, detail="Provide game_date (YYYYMMDD) or game_id (AWY@HOME_YYYYMMDD)")

    url = f"{RAPIDAPI_BASE}/getNFLBettingOdds"
    params = {}
    if game_date:
        params["gameDate"] = game_date
    if game_id:
        params["gameID"] = game_id

    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": RAPIDAPI_HOST,
        "Accept": "application/json",
    }

    async with httpx.AsyncClient(timeout=30) as client:
        try:
            resp = await client.get(url, headers=headers, params=params)
            resp.raise_for_status()
            data = resp.json()
            return {
                "success": True,
                "requested": {"game_date": game_date, "game_id": game_id},
                "status": data.get("statusCode", resp.status_code),
                "data": data.get("body", data),
                "ts": datetime.utcnow().isoformat(),
            }
        except httpx.HTTPStatusError as e:
            detail = e.response.text
            raise HTTPException(status_code=e.response.status_code, detail=detail)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

# Placeholder aggregate endpoint
@app.get("/api/data/aggregate")
async def data_aggregate(
    season: str | None = Query(None),
    week: str | None = Query(None),
    pos: str | None = Query(None),
    team: str | None = Query(None),
    min_fpts: float | None = Query(None),
    max_fpts: float | None = Query(None),
    min_snaps: float | None = Query(None),
    max_snaps: float | None = Query(None),
    limit: int = 500,
    page: int = 1,
):
    return {"items": [], "count": 0}

# ---------------------- Helpers ----------------------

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