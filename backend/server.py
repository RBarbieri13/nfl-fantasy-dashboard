from fastapi import FastAPI, HTTPException, Query, Body
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
from typing import Dict, List, Optional
from datetime import datetime
import asyncio
from uuid import uuid4
import csv
import io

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

# ---------------------- Config ----------------------
MONGO_URL = os.environ.get("MONGO_URL")
DB_NAME = os.environ.get("DB_NAME", "fantasydata")
MAX_PAGES = int(os.environ.get("FANTASYDATA_MAX_PAGES", "25"))
TZ = os.environ.get("SCHED_TZ", "America/Chicago")

# ---------------------- Database ----------------------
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
        # Filter UI interactions - may require refinement after first live run
        try:
            await page.get_by_text("Game", exact=True).click(timeout=10000)
            await page.get_by_text("2024 Regular Season").click(timeout=10000)
            await page.get_by_text(f"{season} Regular Season").click(timeout=10000)
            await page.get_by_text("Week 1").click(timeout=10000)
            await page.get_by_text(f"Week {week}").click(timeout=10000)
            await page.get_by_text("Week 18").click(timeout=10000)
            await page.get_by_text(f"Week {week}").click(timeout=10000)
            await page.get_by_text("Apply Filters").click(timeout=10000)
            await page.wait_for_timeout(1200)
        except Exception:
            # Even if selectors fail, still attempt parse of current page
            pass

        page_index = 1
        while True:
            html = await page.content()
            page_rows = parse_leaders_table_sync(html, season, week)
            if page_rows:
                rows.extend(page_rows)
            # Try next page
            next_btn = page.locator("a:has-text('Next')")
            if await next_btn.count() == 0 or not await next_btn.is_enabled():
                break
            if page_index >= MAX_PAGES:
                break
            await next_btn.click(force=True)
            await page.wait_for_timeout(600)
            page_index += 1
        await browser.close()
    return rows

async def scrape_snap_counts_playwright(season: int, week: int) -> List[Dict]:
    rows: List[Dict] = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(SNAPS_URL, wait_until="domcontentloaded")
        try:
            await page.get_by_text("Game", exact=True).click(timeout=10000)
            await page.get_by_text("2024 Regular Season").click(timeout=10000)
            await page.get_by_text(f"{season} Regular Season").click(timeout=10000)
            await page.get_by_text("Week 1").click(timeout=10000)
            await page.get_by_text(f"Week {week}").click(timeout=10000)
            await page.get_by_text("Week 18").click(timeout=10000)
            await page.get_by_text(f"Week {week}").click(timeout=10000)
            await page.get_by_text("Apply Filters").click(timeout=10000)
            await page.wait_for_timeout(1200)
        except Exception:
            pass
        page_index = 1
        while True:
            html = await page.content()
            table_rows = parse_snap_counts_table_sync(html, season, week)
            if table_rows:
                rows.extend(table_rows)
            next_btn = page.locator("a:has-text('Next')")
            if await next_btn.count() == 0 or not await next_btn.is_enabled():
                break
            if page_index >= MAX_PAGES:
                break
            await next_btn.click(force=True)
            await page.wait_for_timeout(600)
            page_index += 1
        await browser.close()
    return rows

async def scrape_optimizer_dk_playwright(season: int, week: int, slate: Optional[str] = None) -> Dict[str, List[Dict]]:
    """Clicks CSV and parses download; chooses the slate with the most games; returns dict with prices, projections.
    We store slate_name for traceability.
    """
    prices: List[Dict] = []
    projections: List[Dict] = []
    selected_slate_name = None
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(accept_downloads=True)
        page = await ctx.new_page()
        await page.goto(OPTIMIZER_URL, wait_until="domcontentloaded")
        try:
            await page.get_by_text("DraftKings", exact=True).click(timeout=10000)
        except Exception:
            pass

        # Try to select the slate with the largest number of games
        try:
            # Heuristic: open slate dropdown and pick the option containing "Games" with the highest number
            options = page.locator("text=/\\d+ Games/")
            count = await options.count()
            best_i = -1
            best_games = -1
            for i in range(count):
                txt = await options.nth(i).inner_text()
                # Parse number
                import re
                m = re.search(r"(\d+)\s+Games", txt)
                if m:
                    g = int(m.group(1))
                    if g > best_games:
                        best_games = g
                        best_i = i
            if best_i >= 0:
                selected_slate_name = await options.nth(best_i).inner_text()
                await options.nth(best_i).click(timeout=8000)
                await page.wait_for_timeout(800)
        except Exception:
            pass

        # If slate provided explicitly, prefer it
        if slate and not selected_slate_name:
            try:
                await page.get_by_text(slate).click(timeout=8000)
                selected_slate_name = slate
            except Exception:
                pass

        # Click CSV export
        try:
            with page.expect_download() as dl_info:
                await page.get_by_role("button", name="CSV").click(timeout=15000)
            download = await dl_info.value
            path = await download.path()
            if path:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    text = f.read()
                prices, projections = parse_optimizer_csv(text, season, week, selected_slate_name)
        except Exception:
            # If no CSV available, return empty
            pass
        await browser.close()
    return {"prices": prices, "projections": projections}

# --------- Parsers (sync helpers) ---------

def parse_leaders_table_sync(html: str, season: int, week: int) -> List[Dict]:
    """Parse FantasyData leaders table by position-based indices rather than header labels.
    This is more resilient to multi-row headers (RUSHING / PASSING / RECEIVING groups).
    Expected order (based on screenshot):
    0 Player | 1 Pos | 2 Year | 3 Week | 4 DATE | 5 TEAM | 6 OPP | 7 FPTS | 8 Snaps |
    9 Rush ATT | 10 Rush YDS | 11 Rush TD | 12 ATT/TGT | 13 PAT/REC | 14 YDS | 15 TD
    Some pages may omit Snaps; indices shift accordingly. We detect by presence of a currency/number in FPTS column.
    """
    soup = BeautifulSoup(html, "lxml")
    table = soup.find("table")
    if not table:
        return []
    out: List[Dict] = []
    for tr in table.find_all("tr"):
        tds = tr.find_all("td")
        if not tds or len(tds) < 10:
            continue
        vals = [td.get_text(strip=True) for td in tds]

        def g(i):
            return vals[i] if i < len(vals) else ""

        # Try detect whether Snaps column exists at index 8 by checking that FPTS at index 7 looks numeric
        # If g(7) is not numeric, shift by one (i.e., snaps missing)
        def is_num(s):
            try:
                float(str(s).replace(",", ""))
                return True
            except:
                return False
        fpts_idx = 7
        snaps_idx = 8
        if not is_num(g(7)) and is_num(g(8)):
            # Probably missing OPP or FPTS shifted; fallback to best guess
            fpts_idx = 8
            snaps_idx = 9

        player_name = g(0)
        # Sometimes first cell contains anchor; get inner text
        if not player_name:
            a = tds[0].find("a")
            if a:
                player_name = a.get_text(strip=True)

        row = {
            "_id": str(uuid4()),
            "Season": str(season),
            "Week": str(week),
            "Player": player_name or None,
            "Pos": g(1) or None,
            "DATE": g(4) or None,
            "TEAM": g(5) or None,
            "OPP": g(6) or None,
            "FPTS": try_float(g(fpts_idx)),
            "Snaps": try_float(g(snaps_idx)),
            # Rushing
            "RushAtt": try_float(g(snaps_idx + 1)),
            "RushYds": try_float(g(snaps_idx + 2)),
            "RushTD": try_float(g(snaps_idx + 3)),
            # Passing/Receiving combined
            "Tgt": try_float(g(snaps_idx + 4)),
            "Rec": try_float(g(snaps_idx + 5)),
            "RecYds": try_float(g(snaps_idx + 6)),
            "RecTD": try_float(g(snaps_idx + 7)),
            # For QBs, these two represent pass attempts/completions in earlier layout; keep placeholders
            "PassAtt": try_float(g(snaps_idx + 4)),
            "PassYds": try_float(g(snaps_idx + 6)),
            "PassTD": try_float(g(snaps_idx + 7)),
        }
        # Basic validation: require Player and TEAM at least
        if row["Player"] and row["TEAM"]:
            out.append(row)
    return out


def parse_snap_counts_table_sync(html: str, season: int, week: int) -> List[Dict]:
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
            "TEAM": data.get("TEAM") or data.get("Team"),
            "Snaps": try_float(data.get("Snaps") or data.get("Snap Cnt") or data.get("SnapCount")),
        })
    return out


def parse_optimizer_csv(text: str, season: int, week: int, slate_name: Optional[str]) -> (List[Dict], List[Dict]):
    prices: List[Dict] = []
    projections: List[Dict] = []
    reader = csv.DictReader(io.StringIO(text))
    for row in reader:
        player = row.get("NAME") or row.get("Name") or row.get("Player")
        team = row.get("TEAM") or row.get("Team")
        pos = row.get("POS") or row.get("Pos")
        salary = try_float(row.get("$") or row.get("Salary") or row.get("DK Salary") or row.get("SALARY"))
        proj = try_float(row.get("PROJ") or row.get("Projection") or row.get("DK Proj") or row.get("POINTS"))
        base = {"_id": str(uuid4()), "Season": str(season), "Week": str(week), "Player": player, "TEAM": team, "Pos": pos, "slate_name": slate_name}
        if salary is not None:
            prices.append({**base, "DKSalary": salary})
        if proj is not None:
            projections.append({**base, "DKProj": proj})
    return prices, projections

# --------- Upsert helper ---------
async def upsert_many(collection, docs: List[Dict], keys: List[str]):
    if not docs:
        return 0
    count = 0
    for d in docs:
        filt = {k: d.get(k) for k in keys}
        d.setdefault("createdAt", datetime.utcnow().isoformat())
        d["updatedAt"] = datetime.utcnow().isoformat()
        update_doc = {k: v for k, v in d.items() if k != "_id"}
        await collection.update_one(filt, {"$set": update_doc}, upsert=True)
        count += 1
    return count

# --------- Ingestion endpoints ---------
@app.post("/api/ingest/run")
async def ingest_run(season: int = Body(...), week: int = Body(...)):
    db = await get_db()
    total = 0
    # Leaders
    rows = await scrape_leaders_playwright(season, week)
    total += await upsert_many(db.box_scores, rows, ["Season", "Week", "Player", "TEAM"])
    # Snap counts
    snaps = await scrape_snap_counts_playwright(season, week)
    total += await upsert_many(db.snap_counts, snaps, ["Season", "Week", "Player", "TEAM"])
    # DFS optimizer (largest slate)
    dk = await scrape_optimizer_dk_playwright(season, week)
    total += await upsert_many(db.dfs_prices, dk.get("prices", []), ["Season", "Week", "Player", "TEAM"])
    total += await upsert_many(db.dfs_projections, dk.get("projections", []), ["Season", "Week", "Player", "TEAM"])
    run = {"type": "week", "season": season, "week": week, "createdAt": datetime.utcnow().isoformat(), "count": total, "status": "ok"}
    await db.ingest_runs.insert_one(run)
    return {"status": "ok", "inserted_or_updated": total}

@app.post("/api/ingest/bootstrap")
async def ingest_bootstrap():
    """Kick off a background bootstrap job and return immediately with run_id."""
    db = await get_db()
    run_id = str(uuid4())
    doc = {
        "runId": run_id,
        "type": "bootstrap",
        "createdAt": datetime.utcnow().isoformat(),
        "status": "running",
        "progress": {"totalWeeks": 19, "completed": 0},
        "count": 0,
    }
    await db.ingest_runs.insert_one(doc)
    asyncio.create_task(_bootstrap_worker(run_id))
    return {"status": "started", "run_id": run_id}

async def _bootstrap_worker(run_id: str):
    db = await get_db()
    total = 0
    completed = 0
    try:
        for wk in range(1, 19):
            rows = await scrape_leaders_playwright(2024, wk)
            total += await upsert_many(db.box_scores, rows, ["Season", "Week", "Player", "TEAM"])
            snaps = await scrape_snap_counts_playwright(2024, wk)
            total += await upsert_many(db.snap_counts, snaps, ["Season", "Week", "Player", "TEAM"])
            dk = await scrape_optimizer_dk_playwright(2024, wk)
            total += await upsert_many(db.dfs_prices, dk.get("prices", []), ["Season", "Week", "Player", "TEAM"])
            total += await upsert_many(db.dfs_projections, dk.get("projections", []), ["Season", "Week", "Player", "TEAM"])
            completed += 1
            await db.ingest_runs.update_one({"runId": run_id}, {"$set": {"progress.completed": completed, "count": total}})
        rows = await scrape_leaders_playwright(2025, 1)
        total += await upsert_many(db.box_scores, rows, ["Season", "Week", "Player", "TEAM"])
        snaps = await scrape_snap_counts_playwright(2025, 1)
        total += await upsert_many(db.snap_counts, snaps, ["Season", "Week", "Player", "TEAM"])
        dk = await scrape_optimizer_dk_playwright(2025, 1)
        total += await upsert_many(db.dfs_prices, dk.get("prices", []), ["Season", "Week", "Player", "TEAM"])
        total += await upsert_many(db.dfs_projections, dk.get("projections", []), ["Season", "Week", "Player", "TEAM"])
        completed += 1
        await db.ingest_runs.update_one({"runId": run_id}, {"$set": {"progress.completed": completed, "count": total}})
        await db.ingest_runs.update_one({"runId": run_id}, {"$set": {"status": "ok", "finishedAt": datetime.utcnow().isoformat()}})
    except Exception as e:
        await db.ingest_runs.update_one({"runId": run_id}, {"$set": {"status": "error", "error": str(e), "finishedAt": datetime.utcnow().isoformat(), "count": total, "progress.completed": completed}})

@app.get("/api/ingest/status")
async def ingest_status(limit: int = 10):
    db = await get_db()
    cur = db.ingest_runs.find({}).sort("createdAt", -1).limit(limit)
    runs = []
    async for r in cur:
        if "_id" in r:
            r["_id"] = str(r["_id"])
        runs.append(r)
    return {"runs": runs}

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
    rows = []
    async for r in cur:
        if "_id" in r:
            r["_id"] = str(r["_id"])
        # Enrich with DFS price/projection if present
        key = {"Season": r.get("Season"), "Week": r.get("Week"), "Player": r.get("Player"), "TEAM": r.get("TEAM")}
        price = await db.dfs_prices.find_one(key)
        proj = await db.dfs_projections.find_one(key)
        if price:
            r["DKSalary"] = price.get("DKSalary")
            r["slate_name"] = price.get("slate_name") or r.get("slate_name")
        if proj:
            r["DKProj"] = proj.get("DKProj")
            r["slate_name"] = proj.get("slate_name") or r.get("slate_name")
        rows.append(r)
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
        _scheduler = AsyncIOScheduler(timezone=TZ)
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
    # Kept minimal to avoid bloat; mock remains for timeline
    return {"week": week, "players": {"QB": [], "RB": [], "WR": [], "TE": []}}