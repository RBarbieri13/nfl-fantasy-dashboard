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

# NEW: Playwright automation
from playwright.async_api import async_playwright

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
        await _db.box_scores.create_index([
            ("Season", 1), ("Week", 1), ("Player", 1), ("TEAM", 1)
        ], unique=True, name="box_scores_unique")
        await _db.snap_counts.create_index([
            ("Season", 1), ("Week", 1), ("Player", 1), ("TEAM", 1)
        ], unique=True, name="snap_counts_unique")
        await _db.dfs_prices.create_index([
            ("Season", 1), ("Week", 1), ("Player", 1), ("TEAM", 1)
        ], unique=True, name="dfs_prices_unique")
        await _db.dfs_projections.create_index([
            ("Season", 1), ("Week", 1), ("Player", 1), ("TEAM", 1)
        ], unique=True, name="dfs_projections_unique")
        await _db.ingest_runs.create_index("createdAt")
    return _db

# ---------------------- Health ----------------------
@app.get("/api/")
async def root():
    return {"message": "Timeline API running"}

# ---------------------- Existing timeline endpoints (unchanged) ----------------------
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
async def get_team_timeline(team: str = Query(...), center_week: int = Query(16), season: str = Query("2024-regular")):
    timeline_data = {f"week_{center_week}": get_mock_week_data(team, center_week)}
    return {"team": team, "season": season, "centerWeek": center_week, "weeks": [center_week], "timeline": timeline_data}

@app.get("/api/week-matchups")
async def get_week_matchups(team: str = Query(...), season: str = Query("2024-regular")):
    matchups: Dict[int, Dict] = {}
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

@app.get("/api/seasons")
async def get_seasons():
    return {"seasons": [{"value": "2024-regular", "label": "2024 Regular Season"}, {"value": "2023-regular", "label": "2023 Regular Season"}, {"value": "2022-regular", "label": "2022 Regular Season"}]}

# ---------------------- Ingestion (Playwright) ----------------------
LEADERS_URL = "https://fantasydata.com/nfl/fantasy-football-leaders?scope=game&page=1"
SNAPS_URL = "https://fantasydata.com/nfl/nfl-snap-counts?scope=game"
OPTIMIZER_URL = "https://fantasydata.com/nfl/optimizer"

async def scrape_leaders_playwright(season: int, week: int) -> List[Dict]:
    rows: List[Dict] = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(LEADERS_URL, wait_until="domcontentloaded")
        # Set filters (per UI in user screenshot). These selectors may need tuning on first run.
        # Using labels and text targeting to be resilient.
        await page.click("text=Game", timeout=10000)
        # Season dropdown
        await page.click("text=2024 Regular Season", timeout=10000)
        await page.click(f"text={season} Regular Season", timeout=10000)
        # Week from / to
        await page.click("text=Week 1", timeout=10000)
        await page.click(f"text=Week {week}", timeout=10000)
        await page.click("text=Week 18", timeout=10000)
        await page.click(f"text=Week {week}", timeout=10000)
        # Players / Teams remain All; scoring PPR
        await page.click("text=Apply Filters", timeout=10000)
        await page.wait_for_timeout(1500)

        # Paginate through pages and parse table
        page_index = 1
        while True:
            # Find first table and parse
            html = await page.content()
            page_rows = parse_leaders_table_sync(html, season, week)
            if not page_rows:
                break
            rows.extend(page_rows)
            # Try to click next page if exists
            next_btn = page.locator("a:has-text('Next')")
            if await next_btn.count() == 0:
                break
            if not await next_btn.is_enabled():
                break
            await next_btn.click(force=True)
            await page.wait_for_timeout(800)
            page_index += 1
            if page_index > 200:
                break
        await browser.close()
    return rows

# Sync helper for parsing (reusing BeautifulSoup)
def parse_leaders_table_sync(html: str, season: int, week: int) -> List[Dict]:
    soup = BeautifulSoup(html, "lxml")
    table = soup.find("table")
    if not table:
        return []
    headers = [th.get_text(strip=True) for th in table.find_all("th")]
    out: List[Dict] = []
    for tr in table.find_all("tr"):
        tds = tr.find_all("td")
        if not tds:
            continue
        vals = [td.get_text(strip=True) for td in tds]
        data = {headers[i] if i < len(headers) else f"col{i}": vals[i] for i in range(len(vals))}
        out.append({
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
            "RushAtt": try_float(data.get("ATT") or data.get("RushAtt")),
            "RushYds": try_float(data.get("YDS") or data.get("RushYds")),
            "RushTD": try_float(data.get("TD") or data.get("RushTD")),
            "Tgt": try_float(data.get("ATT / TGT") or data.get("Tgt")),
            "Rec": try_float(data.get("PAT / REC") or data.get("Rec")),
            "RecYds": try_float(data.get("YDS.1") or data.get("RecYds")),
            "RecTD": try_float(data.get("TD.1") or data.get("RecTD")),
            "PassAtt": try_float(data.get("ATT") or data.get("PassAtt")),
            "PassYds": try_float(data.get("YDS") or data.get("PassYds")),
            "PassTD": try_float(data.get("TD") or data.get("PassTD")),
            "INT": try_float(data.get("INT")),
        })
    return out

async def upsert_many(collection, docs: List[Dict], keys: List[str]):
    if not docs:
        return 0
    count = 0
    for d in docs:
        filt = {k: d.get(k) for k in keys}
        d.setdefault("createdAt", datetime.utcnow().isoformat())
        d["updatedAt"] = datetime.utcnow().isoformat()
        await collection.update_one(filt, {"$set": d}, upsert=True)
        count += 1
    return count

@app.post("/api/ingest/run")
async def ingest_run(season: int = Body(...), week: int = Body(...)):
    db = await get_db()
    rows = await scrape_leaders_playwright(season, week)
    total = await upsert_many(db.box_scores, rows, ["Season", "Week", "Player", "TEAM"])
    run = {"type": "week", "season": season, "week": week, "createdAt": datetime.utcnow().isoformat(), "count": total, "status": "ok"}
    await db.ingest_runs.insert_one(run)
    return {"status": "ok", "inserted_or_updated": total}

@app.post("/api/ingest/bootstrap")
async def ingest_bootstrap():
    db = await get_db()
    total = 0
    for wk in range(1, 19):
        rows = await scrape_leaders_playwright(2024, wk)
        total += await upsert_many(db.box_scores, rows, ["Season", "Week", "Player", "TEAM"])
    rows = await scrape_leaders_playwright(2025, 1)
    total += await upsert_many(db.box_scores, rows, ["Season", "Week", "Player", "TEAM"])
    run = {"type": "bootstrap", "createdAt": datetime.utcnow().isoformat(), "count": total, "status": "ok"}
    await db.ingest_runs.insert_one(run)
    return {"status": "ok", "inserted_or_updated": total}

@app.get("/api/ingest/status")
async def ingest_status(limit: int = 10):
    db = await get_db()
    cur = db.ingest_runs.find({}).sort("createdAt", -1).limit(limit)
    return {"runs": [r async for r in cur]}

# ---------------------- Aggregation API ----------------------
@app.get("/api/data/aggregate")
async def data_aggregate(season: Optional[str] = Query(None), week: Optional[str] = Query(None), pos: Optional[str] = Query(None), team: Optional[str] = Query(None), min_fpts: Optional[float] = Query(None), max_fpts: Optional[float] = Query(None), min_snaps: Optional[float] = Query(None), max_snaps: Optional[float] = Query(None), limit: int = 500, page: int = 1):
    db = await get_db()
    q = {}
    if season: q["Season"] = str(season)
    if week: q["Week"] = str(week)
    if pos: q["Pos"] = pos
    if team: q["TEAM"] = team
    if min_fpts is not None or max_fpts is not None:
        q["FPTS"] = {}
        if min_fpts is not None: q["FPTS"]["$gte"] = float(min_fpts)
        if max_fpts is not None: q["FPTS"]["$lte"] = float(max_fpts)
    if min_snaps is not None or max_snaps is not None:
        q["Snaps"] = {}
        if min_snaps is not None: q["Snaps"]["$gte"] = float(min_snaps)
        if max_snaps is not None: q["Snaps"]["$lte"] = float(max_snaps)
    skip = (page - 1) * limit
    cur = db.box_scores.find(q).skip(skip).limit(limit)
    rows = [r async for r in cur]
    # TODO: join with dfs tables when added
    return {"items": rows, "count": len(rows)}

# ---------------------- Scheduler ----------------------
_scheduler: Optional[AsyncIOScheduler] = None

async def scheduled_weekly_refresh():
    try:
        now = datetime.utcnow()
        season = 2025 if now.year >= 2025 else 2024
        week = 1  # TODO: derive current NFL week
        await ingest_run(season=season, week=week)  # type: ignore
    except Exception as e:
        db = await get_db()
        await db.ingest_runs.insert_one({"type": "scheduler-error", "error": str(e), "createdAt": datetime.utcnow().isoformat()})

@app.on_event("startup")
async def on_startup():
    await get_db()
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
    opponents = ["BUF", "MIA", "NYJ", "CIN", "BAL", "CLE", "PIT", "HOU", "IND", "TEN", "JAX", "KC", "LAC", "LV", "DEN"]
    opponent = random.choice([o for o in opponents if o != team])
    is_home = random.choice([True, False])
    team_score = random.randint(17, 35)
    opp_score = random.randint(14, 31)
    result = "W" if team_score > opp_score else "L" if team_score < opp_score else "T"
    return {"week": week, "players": {"QB": [], "RB": [], "WR": [], "TE": []}}