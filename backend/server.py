from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
from typing import Dict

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

@app.get("/api/")
async def root():
    return {"message": "Timeline API running"}

# ---------------------- Timeline-only endpoints ----------------------
@app.get("/api/teams")
async def get_teams(season: str = "2024-regular"):
    # Static list (no external API)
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

@app.get("/api/timeline")
async def get_team_timeline(
    team: str = Query(..., description="Team abbreviation (e.g., ATL)"),
    center_week: int = Query(16, description="Center week for timeline"),
    season: str = Query("2024-regular", description="Season"),
):
    # Always mock data now (no external API)
    timeline_data = {f"week_{center_week}": get_mock_week_data(team, center_week)}
    return {
        "team": team,
        "season": season,
        "centerWeek": center_week,
        "weeks": [center_week],
        "timeline": timeline_data,
    }

@app.get("/api/week-matchups")
async def get_week_matchups(
    team: str = Query(..., description="Team abbreviation"),
    season: str = Query("2024-regular", description="Season"),
):
    # Generate mock matchups without external API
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

@app.get("/api/seasons")
async def get_seasons():
    return {
        "seasons": [
            {"value": "2024-regular", "label": "2024 Regular Season"},
            {"value": "2023-regular", "label": "2023 Regular Season"},
            {"value": "2022-regular", "label": "2022 Regular Season"},
        ]
    }

# ---------------------- Helpers ----------------------

def get_mock_week_data(team: str, week: int) -> dict:
    import random
    opponents = [
        "BUF",
        "MIA",
        "NYJ",
        "CIN",
        "BAL",
        "CLE",
        "PIT",
        "HOU",
        "IND",
        "TEN",
        "JAX",
        "KC",
        "LAC",
        "LV",
        "DEN",
    ]
    opponent = random.choice([o for o in opponents if o != team])
    is_home = random.choice([True, False])
    team_score = random.randint(17, 35)
    opp_score = random.randint(14, 31)
    result = "W" if team_score > opp_score else "L" if team_score < opp_score else "T"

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
                "gameResult": {
                    "result": result,
                    "teamScore": team_score,
                    "opponentScore": opp_score,
                },
                "passing": {
                    "completions": random.randint(18, 35),
                    "attempts": random.randint(28, 48),
                    "yards": random.randint(185, 380),
                    "touchdowns": random.randint(0, 4),
                    "interceptions": random.randint(0, 2),
                    "rating": random.randint(75, 125),
                },
                "rushing": {
                    "attempts": random.randint(1, 6),
                    "yards": random.randint(-5, 25),
                    "touchdowns": random.randint(0, 1),
                    "longRush": random.randint(0, 18),
                },
                "receiving": {
                    "targets": 0,
                    "receptions": 0,
                    "yards": 0,
                    "touchdowns": 0,
                    "longReception": 0,
                },
                "fantasyPoints": round(
                    random.uniform(12.3, 28.7), 2
                ),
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
                "gameResult": {
                    "result": result,
                    "teamScore": team_score,
                    "opponentScore": opp_score,
                },
                "passing": {
                    "completions": 0,
                    "attempts": 0,
                    "yards": 0,
                    "touchdowns": 0,
                    "interceptions": 0,
                    "rating": 0,
                },
                "rushing": {
                    "attempts": random.randint(15, 28),
                    "yards": random.randint(48, 145),
                    "touchdowns": random.randint(0, 3),
                    "longRush": random.randint(12, 42),
                },
                "receiving": {
                    "targets": random.randint(3, 9),
                    "receptions": random.randint(2, 7),
                    "yards": random.randint(8, 55),
                    "touchdowns": random.randint(0, 1),
                    "longReception": random.randint(8, 28),
                },
                "fantasyPoints": round(random.uniform(8.2, 26.8), 2),
            },
            {
                "id": f"rb2_{team}_{week}",
                "name": "Tyler Allgeier" if team == "ATL" else f"{team} RB2",
                "position": "RB",
                "jerseyNumber": 25,
                "team": team,
                "opponent": opponent,
                "isHome": is_home,
                "gameResult": {
                    "result": result,
                    "teamScore": team_score,
                    "opponentScore": opp_score,
                },
                "passing": {
                    "completions": 0,
                    "attempts": 0,
                    "yards": 0,
                    "touchdowns": 0,
                    "interceptions": 0,
                    "rating": 0,
                },
                "rushing": {
                    "attempts": random.randint(6, 15),
                    "yards": random.randint(22, 68),
                    "touchdowns": random.randint(0, 2),
                    "longRush": random.randint(8, 22),
                },
                "receiving": {
                    "targets": random.randint(1, 4),
                    "receptions": random.randint(0, 3),
                    "yards": random.randint(0, 18),
                    "touchdowns": random.randint(0, 1),
                    "longReception": random.randint(0, 15),
                },
                "fantasyPoints": round(random.uniform(3.8, 14.2), 2),
            },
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
                "gameResult": {
                    "result": result,
                    "teamScore": team_score,
                    "opponentScore": opp_score,
                },
                "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0},
                "rushing": {"attempts": random.randint(0, 2), "yards": random.randint(-2, 18), "touchdowns": random.randint(0, 1), "longRush": random.randint(0, 15)},
                "receiving": {
                    "targets": random.randint(8, 15),
                    "receptions": random.randint(4, 11),
                    "yards": random.randint(42, 125),
                    "touchdowns": random.randint(0, 2),
                    "longReception": random.randint(18, 52),
                },
                "fantasyPoints": round(random.uniform(9.4, 24.7), 2),
            },
            {
                "id": f"wr2_{team}_{week}",
                "name": "Darnell Mooney" if team == "ATL" else f"{team} WR2",
                "position": "WR",
                "jerseyNumber": 1,
                "team": team,
                "opponent": opponent,
                "isHome": is_home,
                "gameResult": {
                    "result": result,
                    "teamScore": team_score,
                    "opponentScore": opp_score,
                },
                "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0},
                "rushing": {"attempts": 0, "yards": 0, "touchdowns": 0, "longRush": 0},
                "receiving": {
                    "targets": random.randint(5, 12),
                    "receptions": random.randint(3, 8),
                    "yards": random.randint(28, 95),
                    "touchdowns": random.randint(0, 2),
                    "longReception": random.randint(14, 38),
                },
                "fantasyPoints": round(random.uniform(6.1, 18.9), 2),
            },
            {
                "id": f"wr3_{team}_{week}",
                "name": "Ray-Ray McCloud" if team == "ATL" else f"{team} WR3",
                "position": "WR",
                "jerseyNumber": 14,
                "team": team,
                "opponent": opponent,
                "isHome": is_home,
                "gameResult": {
                    "result": result,
                    "teamScore": team_score,
                    "opponentScore": opp_score,
                },
                "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0},
                "rushing": {"attempts": 0, "yards": 0, "touchdowns": 0, "longRush": 0},
                "receiving": {
                    "targets": random.randint(2, 7),
                    "receptions": random.randint(1, 5),
                    "yards": random.randint(8, 48),
                    "touchdowns": random.randint(0, 1),
                    "longReception": random.randint(8, 24),
                },
                "fantasyPoints": round(random.uniform(2.3, 11.8), 2),
            },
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
                "gameResult": {
                    "result": result,
                    "teamScore": team_score,
                    "opponentScore": opp_score,
                },
                "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0},
                "rushing": {"attempts": 0, "yards": 0, "touchdowns": 0, "longRush": 0},
                "receiving": {
                    "targets": random.randint(4, 10),
                    "receptions": random.randint(2, 7),
                    "yards": random.randint(18, 78),
                    "touchdowns": random.randint(0, 2),
                    "longReception": random.randint(12, 35),
                },
                "fantasyPoints": round(random.uniform(4.7, 16.8), 2),
            },
            {
                "id": f"te2_{team}_{week}",
                "name": "Charlie Woerner" if team == "ATL" else f"{team} TE2",
                "position": "TE",
                "jerseyNumber": 89,
                "team": team,
                "opponent": opponent,
                "isHome": is_home,
                "gameResult": {
                    "result": result,
                    "teamScore": team_score,
                    "opponentScore": opp_score,
                },
                "passing": {"completions": 0, "attempts": 0, "yards": 0, "touchdowns": 0, "interceptions": 0, "rating": 0},
                "rushing": {"attempts": 0, "yards": 0, "touchdowns": 0, "longRush": 0},
                "receiving": {
                    "targets": random.randint(1, 4),
                    "receptions": random.randint(0, 3),
                    "yards": random.randint(0, 25),
                    "touchdowns": random.randint(0, 1),
                    "longReception": random.randint(0, 18),
                },
                "fantasyPoints": round(random.uniform(0.5, 7.2), 2),
            },
        ],
    }

    return {"week": week, "players": mock_players}