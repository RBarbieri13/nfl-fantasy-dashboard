from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional, Dict, Any
import os
from dotenv import load_dotenv
import httpx
import asyncio
from datetime import datetime
import base64
import json
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field
from bson import ObjectId
from draft_data import (
    LEAGUE_SETTINGS, KEEPER_DATA, REMAINING_PICKS, ROUND_BY_ROUND_STRATEGY,
    VALUES_AND_SLEEPERS, PLATFORM_ADP_GAPS, RISK_ASSESSMENT, STACK_COMBINATIONS,
    OPPONENT_ANALYSIS, DEPTH_CHARTS, NEWS_ALERTS, EXPERT_PICKS, POSITION_STRATEGY
)

load_dotenv()

app = FastAPI(title="Fantasy Football Dashboard API")

# CORS configuration
origins = os.getenv("CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MySportsFeeds configuration
MSF_API_KEY = os.getenv("MSF_API_KEY")
MSF_USERNAME = os.getenv("MSF_USERNAME")
MSF_BASE_URL = os.getenv("MSF_BASE_URL", "https://api.mysportsfeeds.com/v2.1/pull/nfl")

# Create HTTP client for MySportsFeeds
client = httpx.AsyncClient()

# MongoDB setup
MONGO_URL = os.environ.get('MONGO_URL')
DB_NAME = os.environ.get('DB_NAME', 'fantasy_dashboard')
mongo_client = AsyncIOMotorClient(MONGO_URL) if MONGO_URL else None
mongo_db = mongo_client[DB_NAME] if mongo_client else None

draftprep_col = mongo_db["draftprep"] if mongo_client is not None else None

async def make_msf_request(endpoint: str, params: dict = None) -> dict:
    """Make authenticated request to MySportsFeeds API"""
    if not MSF_API_KEY or not MSF_USERNAME:
        raise HTTPException(status_code=500, detail="MySportsFeeds API credentials not configured")
    credentials = f"{MSF_USERNAME}:{MSF_API_KEY}"
    auth_header = base64.b64encode(credentials.encode()).decode()
    headers = {"Authorization": f"Basic {auth_header}", "Accept": "application/json"}
    url = f"{MSF_BASE_URL}/{endpoint}"
    try:
        response = await client.get(url, headers=headers, params=params or {})
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 401:
            raise HTTPException(status_code=401, detail="Invalid MySportsFeeds API credentials")
        elif e.response.status_code == 429:
            raise HTTPException(status_code=429, detail="MySportsFeeds API rate limit exceeded")
        else:
            raise HTTPException(status_code=e.response.status_code, detail=f"MySportsFeeds API error: {e.response.text}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error connecting to MySportsFeeds: {str(e)}")

@app.get("/api/")
async def root():
    return {"message": "Fantasy Football Dashboard API is running"}

# ---------------------- Teams / Timeline (existing) ----------------------
@app.get("/api/teams")
async def get_teams(season: str = "2024-regular"):
    try:
        data = await make_msf_request(f"{season}/team_stats_totals.json")
        teams = []
        if "teamStatsTotals" in data:
            for team_stat in data["teamStatsTotals"]:
                team = team_stat.get("team", {})
                teams.append({
                    "id": team.get("id"),
                    "city": team.get("city"),
                    "name": team.get("name"),
                    "abbreviation": team.get("abbreviation")
                })
        teams.sort(key=lambda x: x.get("abbreviation", ""))
        return {"teams": teams}
    except Exception as e:
        mock_teams = [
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
            {"id": 24, "city": "Washington", "name": "Commanders", "abbreviation": "WAS"}
        ]
        return {"teams": mock_teams}

@app.get("/api/timeline")
async def get_team_timeline(
    team: str = Query(..., description="Team abbreviation (e.g., ATL)"),
    center_week: int = Query(16, description="Center week for timeline"),
    season: str = Query("2024-regular", description="Season")
):
    try:
        params = {"team": team, "week": center_week, "position": "QB,RB,WR,TE"}
        try:
            data = await make_msf_request(f"{season}/player_gamelogs.json", params)
            week_players = []
            if "gamelogs" in data:
                for gamelog in data["gamelogs"]:
                    player = gamelog.get("player", {})
                    team_info = gamelog.get("team", {})
                    game = gamelog.get("game", {})
                    stats = gamelog.get("stats", {})
                    passing = stats.get("passing", {})
                    rushing = stats.get("rushing", {})
                    receiving = stats.get("receiving", {})
                    player_data = {
                        "id": player.get("id"),
                        "name": f"{player.get('firstName', '')} {player.get('lastName', '')}".strip(),
                        "position": player.get("primaryPosition"),
                        "jerseyNumber": player.get("jerseyNumber"),
                        "team": team_info.get("abbreviation"),
                        "opponent": get_opponent(game, team),
                        "isHome": is_home_game(game, team),
                        "gameResult": get_game_result(game, team),
                        "passing": {
                            "completions": passing.get("passCompletions", 0),
                            "attempts": passing.get("passAttempts", 0),
                            "yards": passing.get("passYards", 0),
                            "touchdowns": passing.get("passTD", 0),
                            "interceptions": passing.get("passInt", 0),
                            "rating": passing.get("qbRating", 0)
                        },
                        "rushing": {
                            "attempts": rushing.get("rushAttempts", 0),
                            "yards": rushing.get("rushYards", 0),
                            "touchdowns": rushing.get("rushTD", 0),
                            "longRush": rushing.get("rushLong", 0)
                        },
                        "receiving": {
                            "targets": receiving.get("targets", 0),
                            "receptions": receiving.get("receptions", 0),
                            "yards": receiving.get("recYards", 0),
                            "touchdowns": receiving.get("recTD", 0),
                            "longReception": receiving.get("recLong", 0)
                        },
                        "fantasyPoints": calculate_fantasy_points(stats)
                    }
                    week_players.append(player_data)
            timeline_data = {f"week_{center_week}": {"week": center_week, "players": group_players_by_position(week_players)}}
        except Exception:
            timeline_data = {f"week_{center_week}": get_mock_week_data(team, center_week)}
        return {"team": team, "season": season, "centerWeek": center_week, "weeks": [center_week], "timeline": timeline_data}
    except Exception:
        timeline_data = {f"week_{center_week}": get_mock_week_data(team, center_week)}
        return {"team": team, "season": season, "centerWeek": center_week, "weeks": [center_week], "timeline": timeline_data}

@app.get("/api/week-matchups")
async def get_week_matchups(
    team: str = Query(..., description="Team abbreviation"),
    season: str = Query("2024-regular", description="Season")
):
    try:
        matchups = {}
        opponents = ["BUF", "MIA", "NYJ", "CIN", "BAL", "CLE", "PIT", "HOU", "IND", "TEN", "JAX", "KC", "LAC", "LV", "DEN"]
        for week in range(1, 19):
            import random
            opponent = random.choice([o for o in opponents if o != team])
            is_home = random.choice([True, False])
            times = ["Sun 1:00 PM", "Sun 4:05 PM", "Sun 8:20 PM", "Mon 8:15 PM", "Thu 8:15 PM"]
            game_time = random.choice(times)
            total = round(random.uniform(42.5, 52.5) * 2) / 2
            matchups[week] = {"opponent": f"{'vs' if is_home else '@'} {opponent}", "time": game_time, "total": total, "isHome": is_home}
        return {"team": team, "season": season, "matchups": matchups}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ---------------------- Draft Prep Models & Routes ----------------------
class DraftPrepPayload(BaseModel):
    raw: str
    content: dict
    leagueConfig: dict | None = None

@app.get("/api/draftprep")
async def get_draft_prep():
    """Return the latest saved draft prep document. Fallback to empty structure."""
    if draftprep_col is None:
        return {"content": {"sections": [], "meta": {}}, "versions": []}
    doc = await draftprep_col.find_one(sort=[("_id", -1)])
    if not doc:
        return {"content": {"sections": [], "meta": {}}, "versions": []}
    doc["_id"] = str(doc["_id"]) if "_id" in doc else None
    return doc

@app.get("/api/draftprep/versions")
async def list_draftprep_versions():
    if draftprep_col is None:
        return {"versions": []}
    cursor = draftprep_col.find({}, sort=[("_id", -1)])
    versions = []
    async for d in cursor:
        versions.append({
            "id": str(d.get("_id")),
            "createdAt": d.get("createdAt"),
            "hasDepthCharts": bool(d.get("content", {}).get("depthCharts")) or bool(d.get("depthCharts")),
        })
    return {"versions": versions}

@app.post("/api/draftprep")
async def save_draft_prep(payload: DraftPrepPayload):
    if draftprep_col is None:
        raise HTTPException(status_code=500, detail="Database not configured")
    now = datetime.utcnow().isoformat()
    # Normalize to store depthCharts if present in content.meta or content
    doc = {
        "raw": payload.raw,
        "content": payload.content,
        "leagueConfig": payload.leagueConfig,
        "createdAt": now,
    }
    res = await draftprep_col.insert_one(doc)
    count = await draftprep_col.count_documents({})
    if count > 10:
        cursor = draftprep_col.find({}, sort=[("_id", 1)])
        to_delete = []
        async for d in cursor:
            to_delete.append(d["_id"])
            if len(to_delete) > count - 10:
                break
        if to_delete:
            await draftprep_col.delete_many({"_id": {"$in": to_delete}})
    doc["_id"] = str(res.inserted_id)
    return doc

@app.post("/api/draftprep/restore")
async def restore_version(version_id: str = Query(..., description="Version _id to restore")):
    if draftprep_col is None:
        raise HTTPException(status_code=500, detail="Database not configured")
    try:
        oid = ObjectId(version_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid id")
    src = await draftprep_col.find_one({"_id": oid})
    if not src:
        raise HTTPException(status_code=404, detail="Not found")
    new_doc = {k: v for k, v in src.items() if k != "_id"}
    new_doc["createdAt"] = datetime.utcnow().isoformat()
    res = await draftprep_col.insert_one(new_doc)
    return {"restored": version_id, "newId": str(res.inserted_id)}

@app.patch("/api/draftprep/update")
async def update_latest(payload: Dict[str, Any]):
    """Merge-update the latest draftprep doc with provided keys (e.g., depthCharts, risk, adpGaps)."""
    if draftprep_col is None:
        raise HTTPException(status_code=500, detail="Database not configured")
    latest = await draftprep_col.find_one(sort=[("_id", -1)])
    if not latest:
        raise HTTPException(status_code=404, detail="No document to update")
    # Merge into content
    content = latest.get("content", {})
    for key, val in payload.items():
        content[key] = val
    await draftprep_col.update_one({"_id": latest["_id"]}, {"$set": {"content": content}})
    latest = await draftprep_col.find_one({"_id": latest["_id"]})
    latest["_id"] = str(latest["_id"])  # serialize
    return latest

@app.get("/api/draftprep/league-settings")
async def get_league_settings():
    """Get comprehensive league configuration and settings"""
    return {
        "settings": LEAGUE_SETTINGS,
        "keepers": KEEPER_DATA,
        "remaining_picks": REMAINING_PICKS
    }

@app.get("/api/draftprep/strategy")
async def get_draft_strategy():
    """Get round-by-round draft strategy and pick plan"""
    return {
        "round_by_round": ROUND_BY_ROUND_STRATEGY,
        "positional_strategy": {
            "QB": "Superflex format increases value. Daniels keeper provides security.",
            "RB": "Hero RB strategy recommended. Anchor early, handcuff later.",
            "WR": "Nacua keeper enables flexibility. Target 2-3 more for depth.",
            "TE": "Single premium or late stream approach."
        }
    }

@app.get("/api/draftprep/values-sleepers")
async def get_values_and_sleepers():
    """Get tiered value targets and sleeper picks"""
    return VALUES_AND_SLEEPERS

@app.get("/api/draftprep/platform-gaps")
async def get_platform_gaps():
    """Get ADP arbitrage opportunities across platforms"""
    return PLATFORM_ADP_GAPS

@app.get("/api/draftprep/risk-assessment")
async def get_risk_assessment():
    """Get injury/suspension risk matrix"""
    return RISK_ASSSESSMENT

@app.get("/api/draftprep/stacks")
async def get_stack_combinations():
    """Get optimal stack combinations and correlations"""
    return STACK_COMBINATIONS

@app.get("/api/draftprep/opponents")
async def get_opponent_analysis():
    """Get opponent team analysis and tendencies"""
    return OPPONENT_ANALYSIS

@app.get("/api/draftprep/depth-charts")
async def get_depth_charts():
    """Get NFL depth charts with fantasy analysis"""
    return DEPTH_CHARTS

@app.get("/api/draftprep/expert-picks")
async def get_expert_picks():
    """Get comprehensive expert picks and recommendations"""
    return EXPERT_PICKS

@app.get("/api/draftprep/position-strategy")
async def get_position_strategy():
    """Get detailed position-by-position draft strategy"""
    return POSITION_STRATEGY

@app.get("/api/draftprep/news")
async def get_news_alerts():
    """Get latest news and market movement alerts"""
    return {"alerts": NEWS_ALERTS}

@app.get("/api/draftprep/all-data")
async def get_all_draft_data():
    """Get complete draft prep data structure"""
    return {
        "league_settings": LEAGUE_SETTINGS,
        "keepers": KEEPER_DATA,
        "remaining_picks": REMAINING_PICKS,
        "strategy": ROUND_BY_ROUND_STRATEGY,
        "values_sleepers": VALUES_AND_SLEEPERS,
        "platform_gaps": PLATFORM_ADP_GAPS,
        "risk_assessment": RISK_ASSESSMENT,
        "stacks": STACK_COMBINATIONS,
        "opponents": OPPONENT_ANALYSIS,
        "depth_charts": DEPTH_CHARTS,
        "expert_picks": EXPERT_PICKS,
        "position_strategy": POSITION_STRATEGY,
        "news": NEWS_ALERTS
    }

# --------- External Rankings: FantasyPros CSV (from provided public URL) ---------
from functools import lru_cache
import io
import csv

FP_DEFAULT_URL = os.getenv(
    "FP_OP_RANKINGS_URL",
    "https://customer-assets.emergentagent.com/job_gridiron-prep/artifacts/03sgpb3y_FantasyPros_2025_Draft_OP_Rankings%20%281%29.csv",
)

@lru_cache(maxsize=1)
def _parse_fp_csv_cached(csv_text: str):
    f = io.StringIO(csv_text)
    reader = csv.DictReader(f)
    rows = [row for row in reader]
    columns = reader.fieldnames or []
    return {"columns": columns, "rows": rows, "count": len(rows)}

@app.get("/api/draftprep/fantasypros-rankings")
async def get_fantasypros_rankings(url: Optional[str] = Query(None, description="Optional CSV URL override")):
    target_url = url or FP_DEFAULT_URL
    try:
        r = await client.get(target_url, timeout=30.0)
        r.raise_for_status()
        csv_text = r.text
        parsed = _parse_fp_csv_cached(csv_text)
        return {"source": target_url, **parsed}
    except httpx.HTTPError as e:
        raise HTTPException(status_code=502, detail=f"Failed to fetch CSV: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse CSV: {str(e)}")

# ---------------------- Helpers ----------------------

def get_mock_week_data(team: str, week: int) -> dict:
    import random
    opponents = ["BUF", "MIA", "NYJ", "CIN", "BAL", "CLE", "PIT", "HOU", "IND", "TEN", "JAX", "KC", "LAC", "LV", "DEN"]
    opponent = random.choice([o for o in opponents if o != team])
    is_home = random.choice([True, False])
    team_score = random.randint(17, 35)
    opp_score = random.randint(14, 31)
    result = "W" if team_score > opp_score else "L"
    mock_players = {"QB": [{"id": f"qb_{team}_{week}", "name": "Kirk Cousins" if team == "ATL" else f"{team} QB1", "position": "QB", "jerseyNumber": 18, "team": team, "opponent": opponent, "isHome": is_home, "gameResult": {"result": result, "teamScore": team_score, "opponentScore": opp_score}, "passing": {"completions": random.randint(18, 35), "attempts": random.randint(28, 48), "yards": random.randint(185, 380), "touchdowns": random.randint(0, 4), "interceptions": random.randint(0, 2), "rating": random.randint(75, 125)}, "rushing": {"attempts": random.randint(1, 6), "yards": random.randint(-5, 25), "touchdowns": random.randint(0, 1), "longRush": random.randint(0, 18)}, "receiving": {"targets": 0, "receptions": 0, "yards": 0, "touchdowns": 0, "longReception": 0}, "fantasyPoints": random.uniform(12.3, 28.7)}],
                    "RB": [{"id": f"rb1_{team}_{week}", "name": "Bijan Robinson" if team == "ATL" else f"{team} RB1", "position": "RB", "jerseyNumber": 7, "team": team, "opponent": opponent, "isHome": is_home, "gameResult": {"result": result, "teamScore": team_score, "opponentScore": opp_score}, "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0}, "rushing": {"attempts": random.randint(15, 28), "yards": random.randint(48, 145), "touchdowns": random.randint(0, 3), "longRush": random.randint(12, 42)}, "receiving": {"targets": random.randint(3, 9), "receptions": random.randint(2, 7), "yards": random.randint(8, 55), "touchdowns": random.randint(0, 1), "longReception": random.randint(8, 28)}, "fantasyPoints": random.uniform(8.2, 26.8)},
                            {"id": f"rb2_{team}_{week}", "name": "Tyler Allgeier" if team == "ATL" else f"{team} RB2", "position": "RB", "jerseyNumber": 25, "team": team, "opponent": opponent, "isHome": is_home, "gameResult": {"result": result, "teamScore": team_score, "opponentScore": opp_score}, "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0}, "rushing": {"attempts": random.randint(6, 15), "yards": random.randint(22, 68), "touchdowns": random.randint(0, 2), "longRush": random.randint(8, 22)}, "receiving": {"targets": random.randint(1, 4), "receptions": random.randint(0, 3), "yards": random.randint(0, 18), "touchdowns": random.randint(0, 1), "longReception": random.randint(0, 15)}, "fantasyPoints": random.uniform(3.8, 14.2)}],
                    "WR": [{"id": f"wr1_{team}_{week}", "name": "Drake London" if team == "ATL" else f"{team} WR1", "position": "WR", "jerseyNumber": 5, "team": team, "opponent": opponent, "isHome": is_home, "gameResult": {"result": result, "teamScore": team_score, "opponentScore": opp_score}, "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0}, "rushing": {"attempts": random.randint(0, 2), "yards": random.randint(-2, 18), "touchdowns": random.randint(0, 1), "longRush": random.randint(0, 15)}, "receiving": {"targets": random.randint(8, 15), "receptions": random.randint(4, 11), "yards": random.randint(42, 125), "touchdowns": random.randint(0, 2), "longReception": random.randint(18, 52)}, "fantasyPoints": random.uniform(9.4, 24.7)},
                           {"id": f"wr2_{team}_{week}", "name": "Darnell Mooney" if team == "ATL" else f"{team} WR2", "position": "WR", "jerseyNumber": 1, "team": team, "opponent": opponent, "isHome": is_home, "gameResult": {"result": result, "teamScore": team_score, "opponentScore": opp_score}, "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0}, "rushing": {"attempts": 0, "yards": 0, "touchdowns": 0, "longRush": 0}, "receiving": {"targets": random.randint(5, 12), "receptions": random.randint(3, 8), "yards": random.randint(28, 95), "touchdowns": random.randint(0, 2), "longReception": random.randint(14, 38)}, "fantasyPoints": random.uniform(6.1, 18.9)},
                           {"id": f"wr3_{team}_{week}", "name": "Ray-Ray McCloud" if team == "ATL" else f"{team} WR3", "position": "WR", "jerseyNumber": 14, "team": team, "opponent": opponent, "isHome": is_home, "gameResult": {"result": result, "teamScore": team_score, "opponentScore": opp_score}, "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0}, "rushing": {"attempts": 0, "yards": 0, "touchdowns": 0, "longRush": 0}, "receiving": {"targets": random.randint(2, 7), "receptions": random.randint(1, 5), "yards": random.randint(8, 48), "touchdowns": random.randint(0, 1), "longReception": random.randint(8, 24)}, "fantasyPoints": random.uniform(2.3, 11.8)}],
                    "TE": [{"id": f"te1_{team}_{week}", "name": "Kyle Pitts" if team == "ATL" else f"{team} TE1", "position": "TE", "jerseyNumber": 8, "team": team, "opponent": opponent, "isHome": is_home, "gameResult": {"result": result, "teamScore": team_score, "opponentScore": opp_score}, "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0}, "rushing": {"attempts": 0, "yards": 0, "touchdowns": 0, "longRush": 0}, "receiving": {"targets": random.randint(4, 10), "receptions": random.randint(2, 7), "yards": random.randint(18, 78), "touchdowns": random.randint(0, 2), "longReception": random.randint(12, 35)}, "fantasyPoints": random.uniform(4.7, 16.8)},
                           {"id": f"te2_{team}_{week}", "name": "Charlie Woerner" if team == "ATL" else f"{team} TE2", "position": "TE", "jerseyNumber": 89, "team": team, "opponent": opponent, "isHome": is_home, "gameResult": {"result": result, "teamScore": team_score, "opponentScore": opp_score}, "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0}, "rushing": {"attempts": 0, "yards": 0, "touchdowns": 0, "longRush": 0}, "receiving": {"targets": random.randint(1, 4), "receptions": random.randint(0, 3), "yards": random.randint(0, 25), "touchdowns": random.randint(0, 1), "longReception": random.randint(0, 18)}, "fantasyPoints": random.uniform(0.5, 7.2)}]}
    return {"week": week, "players": mock_players}

def get_opponent(game: dict, team_abbr: str) -> str:
    away_team = game.get("awayTeam", {}).get("abbreviation", "")
    home_team = game.get("homeTeam", {}).get("abbreviation", "")
    return home_team if away_team == team_abbr else away_team

def is_home_game(game: dict, team_abbr: str) -> bool:
    home_team = game.get("homeTeam", {}).get("abbreviation", "")
    return home_team == team_abbr

def get_game_result(game: dict, team_abbr: str) -> dict:
    away_team = game.get("awayTeam", {})
    home_team = game.get("homeTeam", {})
    if away_team.get("abbreviation") == team_abbr:
        team_score = away_team.get("score", 0)
        opp_score = home_team.get("score", 0)
    else:
        team_score = home_team.get("score", 0)
        opp_score = away_team.get("score", 0)
    result = "W" if team_score > opp_score else "L" if team_score < opp_score else "T"
    return {"result": result, "teamScore": team_score, "opponentScore": opp_score}

def calculate_fantasy_points(stats: dict) -> float:
    points = 0.0
    passing = stats.get("passing", {})
    points += passing.get("passYards", 0) * 0.04
    points += passing.get("passTD", 0) * 4
    points -= passing.get("passInt", 0) * 2
    rushing = stats.get("rushing", {})
    points += rushing.get("rushYards", 0) * 0.1
    points += rushing.get("rushTD", 0) * 6
    receiving = stats.get("receiving", {})
    points += receiving.get("receptions", 0) * 1
    points += receiving.get("recYards", 0) * 0.1
    points += receiving.get("recTD", 0) * 6
    misc = stats.get("miscellaneous", {})
    points -= misc.get("fumbles", 0) * 2
    return round(points, 2)

def group_players_by_position(players: list) -> dict:
    grouped = {"QB": [], "RB": [], "WR": [], "TE": []}
    for player in players:
        position = player.get("position", "")
        if position in grouped:
            grouped[position].append(player)
    for position in grouped:
        grouped[position].sort(key=lambda x: x.get("fantasyPoints", 0), reverse=True)
    return grouped

@app.get("/api/seasons")
async def get_seasons():
    return {"seasons": [{"value": "2024-regular", "label": "2024 Regular Season"}, {"value": "2023-regular", "label": "2023 Regular Season"}, {"value": "2022-regular", "label": "2022 Regular Season"}]}

@app.on_event("shutdown")
async def shutdown_event():
    await client.aclose()