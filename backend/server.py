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
mongo_client = AsyncIOMotorClient(MONGO_URL) if MONGO_URL else None
mongo_db = mongo_client.get_default_database() if mongo_client else None

draftprep_col = mongo_db["draftprep"] if mongo_db else None

async def make_msf_request(endpoint: str, params: dict = None) -> dict:
    """Make authenticated request to MySportsFeeds API"""
    if not MSF_API_KEY or not MSF_USERNAME:
        raise HTTPException(status_code=500, detail="MySportsFeeds API credentials not configured")
    
    # Create basic auth header
    credentials = f"{MSF_USERNAME}:{MSF_API_KEY}"
    auth_header = base64.b64encode(credentials.encode()).decode()
    
    headers = {
        "Authorization": f"Basic {auth_header}",
        "Accept": "application/json"
    }
    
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

@app.get("/api/teams")
async def get_teams(season: str = "2024-regular"):
    """Get list of NFL teams"""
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
        
        # Sort teams by abbreviation
        teams.sort(key=lambda x: x.get("abbreviation", ""))
        return {"teams": teams}
    except Exception as e:
        # Fallback to mock data for demonstration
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
    """Get timeline data for a specific team and week"""
    try:
        # Get player game logs for this week and team
        params = {
            "team": team,
            "week": center_week,
            "position": "QB,RB,WR,TE"
        }
        
        try:
            data = await make_msf_request(f"{season}/player_gamelogs.json", params)
            
            week_players = []
            if "gamelogs" in data:
                for gamelog in data["gamelogs"]:
                    player = gamelog.get("player", {})
                    team_info = gamelog.get("team", {})
                    game = gamelog.get("game", {})
                    stats = gamelog.get("stats", {})
                    
                    # Extract detailed stats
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
                        
                        # Passing stats
                        "passing": {
                            "completions": passing.get("passCompletions", 0),
                            "attempts": passing.get("passAttempts", 0),
                            "yards": passing.get("passYards", 0),
                            "touchdowns": passing.get("passTD", 0),
                            "interceptions": passing.get("passInt", 0),
                            "rating": passing.get("qbRating", 0)
                        },
                        
                        # Rushing stats
                        "rushing": {
                            "attempts": rushing.get("rushAttempts", 0),
                            "yards": rushing.get("rushYards", 0),
                            "touchdowns": rushing.get("rushTD", 0),
                            "longRush": rushing.get("rushLong", 0)
                        },
                        
                        # Receiving stats
                        "receiving": {
                            "targets": receiving.get("targets", 0),
                            "receptions": receiving.get("receptions", 0),
                            "yards": receiving.get("recYards", 0),
                            "touchdowns": receiving.get("recTD", 0),
                            "longReception": receiving.get("recLong", 0)
                        },
                        
                        # Fantasy points calculation (standard scoring)
                        "fantasyPoints": calculate_fantasy_points(stats)
                    }
                    
                    week_players.append(player_data)
            
            # Group players by position
            timeline_data = {
                f"week_{center_week}": {
                    "week": center_week,
                    "players": group_players_by_position(week_players)
                }
            }
            
        except Exception as week_error:
            # Use mock data for this week
            timeline_data = {
                f"week_{center_week}": get_mock_week_data(team, center_week)
            }
        
        return {
            "team": team,
            "season": season,
            "centerWeek": center_week,
            "weeks": [center_week],
            "timeline": timeline_data
        }
        
    except Exception as e:
        # Fallback to mock data
        timeline_data = {
            f"week_{center_week}": get_mock_week_data(team, center_week)
        }
        
        return {
            "team": team,
            "season": season,
            "centerWeek": center_week,
            "weeks": [center_week],
            "timeline": timeline_data
        }

@app.get("/api/week-matchups")
async def get_week_matchups(
    team: str = Query(..., description="Team abbreviation"),
    season: str = Query("2024-regular", description="Season")
):
    """Get matchup information for all weeks for a team"""
    try:
        # In a real implementation, this would fetch from MySportsFeeds schedule API
        # For now, return mock matchup data
        matchups = {}
        opponents = ["BUF", "MIA", "NYJ", "CIN", "BAL", "CLE", "PIT", "HOU", "IND", "TEN", "JAX", "KC", "LAC", "LV", "DEN"]
        
        for week in range(1, 19):
            import random
            opponent = random.choice([o for o in opponents if o != team])
            is_home = random.choice([True, False])
            
            # Mock game times
            times = ["Sun 1:00 PM", "Sun 4:05 PM", "Sun 8:20 PM", "Mon 8:15 PM", "Thu 8:15 PM"]
            game_time = random.choice(times)
            
            # Mock over/under totals
            total = round(random.uniform(42.5, 52.5) * 2) / 2  # Round to nearest 0.5
            
            matchups[week] = {
                "opponent": f"{'vs' if is_home else '@'} {opponent}",
                "time": game_time,
                "total": total,
                "isHome": is_home
            }
        
        return {"team": team, "season": season, "matchups": matchups}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def get_mock_week_data(team: str, week: int) -> dict:
    """Generate mock data for a specific week and team"""
    import random
    
    # Mock opponents for demonstration
    opponents = ["BUF", "MIA", "NYJ", "CIN", "BAL", "CLE", "PIT", "HOU", "IND", "TEN", "JAX", "KC", "LAC", "LV", "DEN"]
    opponent = random.choice([o for o in opponents if o != team])
    is_home = random.choice([True, False])
    team_score = random.randint(17, 35)
    opp_score = random.randint(14, 31)
    result = "W" if team_score > opp_score else "L"
    
    mock_players = {
        "QB": [
            {
                "id": f"qb_{team}_{week}",
                "name": "Kirk Cousins" if team == "ATL" else f"{team} QB1",
                "position": "QB",
                "jerseyNumber": 18,
                "team": team,
                "opponent": opponent,
                "isHome": is_home,
                "gameResult": {"result": result, "teamScore": team_score, "opponentScore": opp_score},
                "passing": {
                    "completions": random.randint(18, 35),
                    "attempts": random.randint(28, 48),
                    "yards": random.randint(185, 380),
                    "touchdowns": random.randint(0, 4),
                    "interceptions": random.randint(0, 2),
                    "rating": random.randint(75, 125)
                },
                "rushing": {
                    "attempts": random.randint(1, 6),
                    "yards": random.randint(-5, 25),
                    "touchdowns": random.randint(0, 1),
                    "longRush": random.randint(0, 18)
                },
                "receiving": {"targets": 0, "receptions": 0, "yards": 0, "touchdowns": 0, "longReception": 0},
                "fantasyPoints": random.uniform(12.3, 28.7)
            }
        ],
        "RB": [
            {
                "id": f"rb1_{team}_{week}",
                "name": "Bijan Robinson" if team == "ATL" else f"{team} RB1", 
                "position": "RB",
                "jerseyNumber": 7,
                "team": team,
                "opponent": opponent,
                "isHome": is_home,
                "gameResult": {"result": result, "teamScore": team_score, "opponentScore": opp_score},
                "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0},
                "rushing": {
                    "attempts": random.randint(15, 28),
                    "yards": random.randint(48, 145),
                    "touchdowns": random.randint(0, 3),
                    "longRush": random.randint(12, 42)
                },
                "receiving": {
                    "targets": random.randint(3, 9),
                    "receptions": random.randint(2, 7),
                    "yards": random.randint(8, 55),
                    "touchdowns": random.randint(0, 1),
                    "longReception": random.randint(8, 28)
                },
                "fantasyPoints": random.uniform(8.2, 26.8)
            },
            {
                "id": f"rb2_{team}_{week}",
                "name": "Tyler Allgeier" if team == "ATL" else f"{team} RB2",
                "position": "RB", 
                "jerseyNumber": 25,
                "team": team,
                "opponent": opponent,
                "isHome": is_home,
                "gameResult": {"result": result, "teamScore": team_score, "opponentScore": opp_score},
                "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0},
                "rushing": {
                    "attempts": random.randint(6, 15),
                    "yards": random.randint(22, 68),
                    "touchdowns": random.randint(0, 2),
                    "longRush": random.randint(8, 22)
                },
                "receiving": {
                    "targets": random.randint(1, 4),
                    "receptions": random.randint(0, 3),
                    "yards": random.randint(0, 18),
                    "touchdowns": random.randint(0, 1),
                    "longReception": random.randint(0, 15)
                },
                "fantasyPoints": random.uniform(3.8, 14.2)
            }
        ],
        "WR": [
            {
                "id": f"wr1_{team}_{week}",
                "name": "Drake London" if team == "ATL" else f"{team} WR1",
                "position": "WR",
                "jerseyNumber": 5,
                "team": team,
                "opponent": opponent,
                "isHome": is_home,
                "gameResult": {"result": result, "teamScore": team_score, "opponentScore": opp_score},
                "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0},
                "rushing": {
                    "attempts": random.randint(0, 2),
                    "yards": random.randint(-2, 18),
                    "touchdowns": random.randint(0, 1),
                    "longRush": random.randint(0, 15)
                },
                "receiving": {
                    "targets": random.randint(8, 15),
                    "receptions": random.randint(4, 11),
                    "yards": random.randint(42, 125),
                    "touchdowns": random.randint(0, 2),
                    "longReception": random.randint(18, 52)
                },
                "fantasyPoints": random.uniform(9.4, 24.7)
            },
            {
                "id": f"wr2_{team}_{week}",
                "name": "Darnell Mooney" if team == "ATL" else f"{team} WR2",
                "position": "WR",
                "jerseyNumber": 1,
                "team": team,
                "opponent": opponent,
                "isHome": is_home,
                "gameResult": {"result": result, "teamScore": team_score, "opponentScore": opp_score},
                "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0},
                "rushing": {"attempts": 0, "yards": 0, "touchdowns": 0, "longRush": 0},
                "receiving": {
                    "targets": random.randint(5, 12),
                    "receptions": random.randint(3, 8),
                    "yards": random.randint(28, 95),
                    "touchdowns": random.randint(0, 2),
                    "longReception": random.randint(14, 38)
                },
                "fantasyPoints": random.uniform(6.1, 18.9)
            },
            {
                "id": f"wr3_{team}_{week}",
                "name": "Ray-Ray McCloud" if team == "ATL" else f"{team} WR3",
                "position": "WR",
                "jerseyNumber": 14,
                "team": team,
                "opponent": opponent,
                "isHome": is_home,
                "gameResult": {"result": result, "teamScore": team_score, "opponentScore": opp_score},
                "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0},
                "rushing": {"attempts": 0, "yards": 0, "touchdowns": 0, "longRush": 0},
                "receiving": {
                    "targets": random.randint(2, 7),
                    "receptions": random.randint(1, 5),
                    "yards": random.randint(8, 48),
                    "touchdowns": random.randint(0, 1),
                    "longReception": random.randint(8, 24)
                },
                "fantasyPoints": random.uniform(2.3, 11.8)
            }
        ],
        "TE": [
            {
                "id": f"te1_{team}_{week}",
                "name": "Kyle Pitts" if team == "ATL" else f"{team} TE1",
                "position": "TE",
                "jerseyNumber": 8,
                "team": team,
                "opponent": opponent,
                "isHome": is_home,
                "gameResult": {"result": result, "teamScore": team_score, "opponentScore": opp_score},
                "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0},
                "rushing": {"attempts": 0, "yards": 0, "touchdowns": 0, "longRush": 0},
                "receiving": {
                    "targets": random.randint(4, 10),
                    "receptions": random.randint(2, 7),
                    "yards": random.randint(18, 78),
                    "touchdowns": random.randint(0, 2),
                    "longReception": random.randint(12, 35)
                },
                "fantasyPoints": random.uniform(4.7, 16.8)
            },
            {
                "id": f"te2_{team}_{week}",
                "name": "Charlie Woerner" if team == "ATL" else f"{team} TE2",
                "position": "TE",
                "jerseyNumber": 89,
                "team": team,
                "opponent": opponent,
                "isHome": is_home,
                "gameResult": {"result": result, "teamScore": team_score, "opponentScore": opp_score},
                "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0},
                "rushing": {"attempts": 0, "yards": 0, "touchdowns": 0, "longRush": 0},
                "receiving": {
                    "targets": random.randint(1, 4),
                    "receptions": random.randint(0, 3),
                    "yards": random.randint(0, 25),
                    "touchdowns": random.randint(0, 1),
                    "longReception": random.randint(0, 18)
                },
                "fantasyPoints": random.uniform(0.5, 7.2)
            }
        ]
    }
    
    return {
        "week": week,
        "players": mock_players
    }

def get_opponent(game: dict, team_abbr: str) -> str:
    """Extract opponent from game data"""
    away_team = game.get("awayTeam", {}).get("abbreviation", "")
    home_team = game.get("homeTeam", {}).get("abbreviation", "")
    
    if away_team == team_abbr:
        return home_team
    else:
        return away_team

def is_home_game(game: dict, team_abbr: str) -> bool:
    """Check if team is playing at home"""
    home_team = game.get("homeTeam", {}).get("abbreviation", "")
    return home_team == team_abbr

def get_game_result(game: dict, team_abbr: str) -> dict:
    """Get game result for the team"""
    away_team = game.get("awayTeam", {})
    home_team = game.get("homeTeam", {})
    
    if away_team.get("abbreviation") == team_abbr:
        team_score = away_team.get("score", 0)
        opp_score = home_team.get("score", 0)
    else:
        team_score = home_team.get("score", 0)
        opp_score = away_team.get("score", 0)
    
    result = "W" if team_score > opp_score else "L" if team_score < opp_score else "T"
    
    return {
        "result": result,
        "teamScore": team_score,
        "opponentScore": opp_score
    }

def calculate_fantasy_points(stats: dict) -> float:
    """Calculate fantasy points using standard scoring"""
    points = 0.0
    
    # Passing stats
    passing = stats.get("passing", {})
    points += passing.get("passYards", 0) * 0.04  # 1 point per 25 yards
    points += passing.get("passTD", 0) * 4  # 4 points per TD
    points -= passing.get("passInt", 0) * 2  # -2 points per INT
    
    # Rushing stats
    rushing = stats.get("rushing", {})
    points += rushing.get("rushYards", 0) * 0.1  # 1 point per 10 yards
    points += rushing.get("rushTD", 0) * 6  # 6 points per TD
    
    # Receiving stats
    receiving = stats.get("receiving", {})
    points += receiving.get("receptions", 0) * 1  # 1 point per reception (PPR)
    points += receiving.get("recYards", 0) * 0.1  # 1 point per 10 yards
    points += receiving.get("recTD", 0) * 6  # 6 points per TD
    
    # Fumbles (if available)
    misc = stats.get("miscellaneous", {})
    points -= misc.get("fumbles", 0) * 2  # -2 points per fumble
    
    return round(points, 2)

def group_players_by_position(players: list) -> dict:
    """Group players by position"""
    grouped = {"QB": [], "RB": [], "WR": [], "TE": []}
    
    for player in players:
        position = player.get("position", "")
        if position in grouped:
            grouped[position].append(player)
    
    # Sort players within each position by fantasy points (descending)
    for position in grouped:
        grouped[position].sort(key=lambda x: x.get("fantasyPoints", 0), reverse=True)
    
    return grouped

@app.get("/api/seasons")
async def get_seasons():
    """Get available seasons"""
    # For now, return recent seasons

# -------- Draft Prep Models & Routes ---------
class DraftPrepPayload(BaseModel):
    raw: str
    content: dict
    leagueConfig: dict | None = None

@app.get("/api/draftprep")
async def get_draft_prep():
    """Return the latest saved draft prep document. Fallback to empty structure."""
    if not draftprep_col:
        return {"content": {"sections": [], "meta": {}}, "versions": []}
    doc = await draftprep_col.find_one(sort=[("_id", -1)])
    if not doc:
        return {"content": {"sections": [], "meta": {}}, "versions": []}
    # Convert ObjectId to str for _id
    doc["_id"] = str(doc["_id"]) if "_id" in doc else None
    return doc

@app.post("/api/draftprep")
async def save_draft_prep(payload: DraftPrepPayload):
    """Save a new draft prep version. Keep last 10 versions."""
    if not draftprep_col:
        raise HTTPException(status_code=500, detail="Database not configured")

    now = datetime.utcnow().isoformat()
    doc = {
        "raw": payload.raw,
        "content": payload.content,
        "leagueConfig": payload.leagueConfig,
        "createdAt": now,
    }
    res = await draftprep_col.insert_one(doc)

    # Trim to last 10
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

    return {
        "seasons": [
            {"value": "2024-regular", "label": "2024 Regular Season"},
            {"value": "2023-regular", "label": "2023 Regular Season"},
            {"value": "2022-regular", "label": "2022 Regular Season"}
        ]
    }

@app.on_event("shutdown")
async def shutdown_event():
    await client.aclose()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)