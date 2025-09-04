from fastapi import FastAPI, HTTPException, Query, Body
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
from typing import Dict, List, Optional
from datetime import datetime
import asyncio
from uuid import uuid4

# Third-party
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import httpx
from bs4 import BeautifulSoup
from motor.motor_asyncio import AsyncIOMotorClient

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

# ---------------------- Database ----------------------
MONGO_URL = os.environ.get("MONGO_URL")
DB_NAME = os.environ.get("DB_NAME", "fantasydata")

mongo_client: Optional[AsyncIOMotorClient] = None
_db = None

async def get_db():
    global mongo_client, _db
    if mongo_client is None:
        if not MONGO_URL:
            raise RuntimeError("MONGO_URL not configured")
        mongo_client = AsyncIOMotorClient(MONGO_URL)
        _db = mongo_client[DB_NAME]
        # Ensure indexes
        await _db.box_scores.create_index(
            [
                ("Season", 1), ("Week", 1), ("Player", 1), ("TEAM", 1)
            ],
            unique=True,
            name="box_scores_unique",
        )
        await _db.snap_counts.create_index(
            [("Season", 1), ("Week", 1), ("Player", 1), ("TEAM", 1)],
            unique=True,
            name="snap_counts_unique",
        )
        await _db.dfs_prices.create_index(
            [("Season", 1), ("Week", 1), ("Player", 1), ("TEAM", 1)],
            unique=True,
            name="dfs_prices_unique",
        )
        await _db.dfs_projections.create_index(
            [("Season", 1), ("Week", 1), ("Player", 1), ("TEAM", 1)],
            unique=True,
            name="dfs_projections_unique",
        )
        await _db.ingest_runs.create_index("createdAt")
    return _db

# ---------------------- Health ----------------------
@app.get("/api/")
async def root():
    return {"message": "Timeline API running"}

# ---------------------- Timeline-only endpoints (existing) ----------------------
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

@app.get("/api/timeline")
async def get_team_timeline(
    team: str = Query(..., description="Team abbreviation (e.g., ATL)"),
    center_week: int = Query(16, description="Center week for timeline"),
    season: str = Query("2024-regular", description="Season"),
):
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

# ---------------------- FantasyData Scraper (httpx) ----------------------
FANTASYDATA_USERNAME = os.environ.get("FANTASYDATA_USERNAME")
FANTASYDATA_PASSWORD = os.environ.get("FANTASYDATA_PASSWORD")

LOGIN_URL = "https://fantasydata.com/account/login"  # best guess; may change
LEADERS_URL = "https://fantasydata.com/nfl/fantasy-football-leaders"
SNAPS_URL = "https://fantasydata.com/nfl/nfl-snap-counts"
OPTIMIZER_URL = "https://fantasydata.com/nfl/optimizer"

class FantasyDataClient:
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30, follow_redirects=True)
        self.authenticated = False

    async def login(self):
        """Attempts a form-based login and stores session cookies in the client.
        If FantasyData uses dynamic/JS auth, we will later replace this with Playwright.
        """
        if not FANTASYDATA_USERNAME or not FANTASYDATA_PASSWORD:
            raise HTTPException(status_code=500, detail="FantasyData credentials missing")
        # Fetch login page to get any anti-CSRF token
        r = await self.client.get(LOGIN_URL)
        if r.status_code >= 400:
            raise HTTPException(status_code=502, detail="FantasyData login page unavailable")
        soup = BeautifulSoup(r.text, "lxml")
        token = None
        token_input = soup.find("input", {"name": "__RequestVerificationToken"})
        if token_input:
            token = token_input.get("value")
        form_data = {
            "Email": FANTASYDATA_USERNAME,
            "Password": FANTASYDATA_PASSWORD,
            "RememberMe": "true",
        }
        if token:
            form_data["__RequestVerificationToken"] = token
        login_resp = await self.client.post(LOGIN_URL, data=form_data)
        if login_resp.status_code >= 400:
            raise HTTPException(status_code=502, detail="FantasyData login failed")
        # Consider authenticated if we can reach a protected page
        test = await self.client.get(LEADERS_URL)
        self.authenticated = test.status_code < 400
        if not self.authenticated:
            raise HTTPException(status_code=502, detail="FantasyData auth did not persist; may require JS login")

    async def fetch_week_leaders(self, season: int, week: int, ppr: bool = True) -> List[Dict]:
        if not self.authenticated:
            await self.login()
        page = 1
        results: List[Dict] = []
        while True:
            params = {
                "scope": "game",
                "page": page,
            }
            # The filters seem to be driven by UI; if the server honors query params like season/week,
            # they might be named differently. We'll try common names; otherwise we'll need Playwright.
            params.update({
                "season": f"{season} Regular Season",
                "startWeek": week,
                "endWeek": week,
                "players": "All Players",
                "teams": "All Teams",
                "scoring": "PPR" if ppr else "Standard",
            })
            resp = await self.client.get(LEADERS_URL, params=params)
            if resp.status_code >= 400:
                break
            rows = parse_leaders_table(resp.text, season, week)
            if not rows:
                break
            results.extend(rows)
            page += 1
            # Safety: stop after 200 pages
            if page > 200:
                break
        return results

async def parse_leaders_table(html: str, season: int, week: int) -> List[Dict]:
    soup = BeautifulSoup(html, "lxml")
    table = soup.find("table")
    if not table:
        return []
    headers = [th.get_text(strip=True) for th in table.find_all("th")]
    rows: List[Dict] = []
    for tr in table.find_all("tr"):
        tds = tr.find_all("td")
        if not tds or len(tds) < 5:
            continue
        values = [td.get_text(strip=True) for td in tds]
        data = {headers[i] if i < len(headers) else f"col{i}": values[i] for i in range(len(values))}
        # Normalize common fields
        row = {
            "_id": str(uuid4()),
            "Season": str(season),
            "Week": str(week),
            "Player": data.get("Player") or data.get("Name"),
            "Pos": data.get("Pos") or data.get("Position"),
            "DATE": data.get("DATE") or data.get("Date"),
            "TEAM": data.get("TEAM") or data.get("Team"),
            "OPP": data.get("OPP") or data.get("Opp"),
            "FPTS": try_float(data.get("FPTS") or data.get("FPts")),
            "Snaps": try_float(data.get("Snaps") or data.get("Snap Cnt") or data.get("SnapCount")),
            # Rushing
            "RushAtt": try_float(data.get("ATT") or data.get("RushAtt")),
            "RushYds": try_float(data.get("YDS") or data.get("RushYds")),
            "RushTD": try_float(data.get("TD") or data.get("RushTD")),
            # Receiving
            "Tgt": try_float(data.get("ATT / TGT") or data.get("Tgt")),
            "Rec": try_float(data.get("PAT / REC") or data.get("Rec")),
            "RecYds": try_float(data.get("YDS.1") or data.get("RecYds")),
            "RecTD": try_float(data.get("TD.1") or data.get("RecTD")),
            # Passing
            "PassAtt": try_float(data.get("ATT") or data.get("PassAtt")),
            "PassYds": try_float(data.get("YDS") or data.get("PassYds")),
            "PassTD": try_float(data.get("TD") or data.get("PassTD")),
            "INT": try_float(data.get("INT")),
        }
        rows.append(row)
    return rows

# ---------------------- Ingestion helpers ----------------------
async def upsert_many(collection, docs: List[Dict], keys: List[str]):
    if not docs:
        return 0
    inserted_or_updated = 0
    for d in docs:
        filt = {k: d.get(k) for k in keys}
        d.setdefault("createdAt", datetime.utcnow().isoformat())
        d["updatedAt"] = datetime.utcnow().isoformat()
        await collection.update_one(filt, {"$set": d}, upsert=True)
        inserted_or_updated += 1
    return inserted_or_updated

# ---------------------- Ingestion API ----------------------
@app.post("/api/ingest/bootstrap")
async def ingest_bootstrap():
    """One-time load: 2024 Weeks 1-18 + 2025 Week 1"""
    db = await get_db()
    client = FantasyDataClient()
    total = 0
    # 2024 full regular season
    for wk in range(1, 19):
        rows = await client.fetch_week_leaders(2024, wk)
        c = await upsert_many(db.box_scores, rows, ["Season", "Week", "Player", "TEAM"]) 
        total += c
    # 2025 week 1
    rows = await client.fetch_week_leaders(2025, 1)
    total += await upsert_many(db.box_scores, rows, ["Season", "Week", "Player", "TEAM"]) 

    run = {
        "type": "bootstrap",
        "createdAt": datetime.utcnow().isoformat(),
        "count": total,
        "status": "ok",
    }
    await db.ingest_runs.insert_one(run)
    return {"status": "ok", "inserted_or_updated": total}

@app.post("/api/ingest/run")
async def ingest_run(season: int = Body(...), week: int = Body(...)):
    db = await get_db()
    client = FantasyDataClient()
    rows = await client.fetch_week_leaders(season, week)
    total = await upsert_many(db.box_scores, rows, ["Season", "Week", "Player", "TEAM"]) 
    run = {
        "type": "week",
        "season": season,
        "week": week,
        "createdAt": datetime.utcnow().isoformat(),
        "count": total,
        "status": "ok",
    }
    await db.ingest_runs.insert_one(run)
    return {"status": "ok", "inserted_or_updated": total}

@app.get("/api/ingest/status")
async def ingest_status(limit: int = 10):
    db = await get_db()
    cur = db.ingest_runs.find({}).sort("createdAt", -1).limit(limit)
    return {"runs": [r async for r in cur]}

# ---------------------- Aggregation API ----------------------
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
    db = await get_db()
    q = {}
    if season:
        q["Season"] = str(season)
    if week:
        q["Week"] = str(week)
    if pos:
        q["Pos"] = pos
    if team:
        q["TEAM"] = team
    if min_fpts is not None or max_fpts is not None:
        q["FPTS"] = {}
        if min_fpts is not None:
            q["FPTS"]["$gte"] = float(min_fpts)
        if max_fpts is not None:
            q["FPTS"]["$lte"] = float(max_fpts)
    if min_snaps is not None or max_snaps is not None:
        q["Snaps"] = {}
        if min_snaps is not None:
            q["Snaps"]["$gte"] = float(min_snaps)
        if max_snaps is not None:
            q["Snaps"]["$lte"] = float(max_snaps)

    skip = (page - 1) * limit
    cur = db.box_scores.find(q).skip(skip).limit(limit)
    rows = [r async for r in cur]

    # Enrich with DFS price/projection if present
    # naive join by Player/Season/Week/TEAM
    for r in rows:
        key = {"Season": r.get("Season"), "Week": r.get("Week"), "Player": r.get("Player"), "TEAM": r.get("TEAM")}
        price = await db.dfs_prices.find_one(key)
        proj = await db.dfs_projections.find_one(key)
        if price:
            r["DKSalary"] = price.get("DKSalary")
        if proj:
            r["DKProj"] = proj.get("DKProj")

    return {"items": rows, "count": len(rows)}

# ---------------------- Scheduler ----------------------
_scheduler: Optional[AsyncIOScheduler] = None

async def scheduled_weekly_refresh():
    """Refresh current and next week box scores (idempotent upsert)."""
    try:
        now = datetime.utcnow()
        # Simple season/week inference; adjust as needed
        season = 2025 if now.year >= 2025 else 2024
        week = 1  # placeholder; in real impl derive current NFL week
        await ingest_run(season=season, week=week)  # type: ignore
    except Exception as e:
        db = await get_db()
        await db.ingest_runs.insert_one({
            "type": "scheduler-error",
            "error": str(e),
            "createdAt": datetime.utcnow().isoformat(),
        })

@app.on_event("startup")
async def on_startup():
    # Initialize DB connection early
    await get_db()
    # Start scheduler at 8:00 AM America/Chicago
    global _scheduler
    if _scheduler is None:
        _scheduler = AsyncIOScheduler(timezone="America/Chicago")
        trigger = CronTrigger(hour=8, minute=0)
        _scheduler.add_job(lambda: asyncio.create_task(scheduled_weekly_refresh()), trigger)
        _scheduler.start()

# ---------------------- Helpers ----------------------

def try_float(v):
    try:
        if v is None:
            return None
        if isinstance(v, (int, float)):
            return float(v)
        sv = str(v).replace(",", "").strip()
        if sv == "":
            return None
        return float(sv)
    except Exception:
        return None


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