@@
-from dotenv import load_dotenv
+from dotenv import load_dotenv
@@
-import httpx
+import httpx
+from apscheduler.schedulers.asyncio import AsyncIOScheduler
+from apscheduler.triggers.cron import CronTrigger
@@
 _db = None
+_scheduler: Optional[AsyncIOScheduler] = None
@@
 async def get_db():
@@
         await _db.dfs_salaries.create_index([
             ("Season", 1), ("Week", 1), ("Player", 1), ("TEAM", 1)
         ], name="dfs_idx")
     return _db
@@
 async def _dfs_get_for_date(date_str_yyyymmdd: str) -> Any:
@@
         return data.get("body", data)
@@
 def _is_offensive_pos(pos: Optional[str]) -> bool:
@@
     return p in {"QB", "RB", "WR", "TE"}
@@
 @app.post("/api/dfs/load_week")
 async def dfs_load_week(season: int = Body(...), week: int = Body(...)):
@@
             name = _norm_name(ent.get("playerName") or ent.get("name") or ent.get("fullName"))
             pos = ent.get("pos") or ent.get("position")
             team = ent.get("team") or ent.get("teamAbv") or ent.get("teamTricode")
             # Salary fields (varies): salary, dkSalary, dk, etc.
             sal_raw = ent.get("salary") or ent.get("dkSalary") or ent.get("DKSalary") or ent.get("dk") or ent.get("$")
+            # Projection fields
+            proj_raw = ent.get("proj") or ent.get("projection") or ent.get("DKProj") or ent.get("dkProj") or ent.get("points")
             try:
                 salary = float(str(sal_raw).replace(",", "")) if sal_raw is not None else None
             except Exception:
                 salary = None
+            try:
+                proj = float(str(proj_raw).replace(",", "")) if proj_raw is not None else None
+            except Exception:
+                proj = None
             if not (_is_offensive_pos(pos) and name and team and salary is not None):
                 continue
             doc = {
                 "Season": str(season),
                 "Week": str(week),
                 "DATE": ymd,
                 "Player": name,
                 "TEAM": str(team).upper(),
                 "Pos": str(pos).upper() if pos else None,
                 "DKSalary": salary,
+                "DKProj": proj,
             }
             # Upsert by Season/Week/Player/TEAM
             await db.dfs_salaries.update_one({
                 "Season": doc["Season"],
                 "Week": doc["Week"],
                 "Player": doc["Player"],
                 "TEAM": doc["TEAM"],
             }, {"$set": doc}, upsert=True)
             total += 1
     return {"status": "ok", "season": season, "week": week, "inserted_or_updated": total}
+
+@app.post("/api/dfs/load_all")
+async def dfs_load_all():
+    """Load DFS salaries+projections for all season/week combos present in nflverse_box_scores."""
+    db = await get_db()
+    combos = await db.nflverse_box_scores.distinct("Season")
+    total = 0
+    # Build set of (Season, Week) from box scores for efficiency
+    pipeline = [
+        {"$group": {"_id": {"Season": "$Season", "Week": "$Week"}}}
+    ]
+    groups = [g async for g in db.nflverse_box_scores.aggregate(pipeline)]
+    for g in groups:
+        s = g["_id"].get("Season")
+        w = g["_id"].get("Week")
+        if not s or not w:
+            continue
+        try:
+            res = await dfs_load_week(season=int(s), week=int(w))  # type: ignore
+            total += res.get("inserted_or_updated", 0) if isinstance(res, dict) else 0
+        except Exception:
+            continue
+    return {"status": "ok", "inserted_or_updated": total}
@@
     for r in items:
@@
         if dfs and dfs.get("DKSalary") is not None:
             r["DKSalary"] = dfs.get("DKSalary")
+        if dfs and dfs.get("DKProj") is not None:
+            r["DKProj"] = dfs.get("DKProj")
@@
     return {"items": items, "count": total, "season": season, "week": week}
+
+# ---------------- Scheduler ----------------
+
+@app.on_event("startup")
+async def on_startup_scheduler():
+    # Initialize DB
+    await get_db()
+    # Start daily DFS refresh at 8:10 AM America/Chicago
+    global _scheduler
+    if _scheduler is None:
+        _scheduler = AsyncIOScheduler(timezone="America/Chicago")
+        # Refresh most recent season/week present in box_scores
+        async def refresh_latest():
+            db = await get_db()
+            # Find latest season and week from existing data
+            latest = await db.nflverse_box_scores.aggregate([
+                {"$addFields": {"iSeason": {"$toInt": "$Season"}, "iWeek": {"$toInt": "$Week"}}},
+                {"$sort": {"iSeason": -1, "iWeek": -1}},
+                {"$limit": 1}
+            ]).to_list(length=1)
+            if latest:
+                s = int(latest[0].get("iSeason", 0))
+                w = int(latest[0].get("iWeek", 0))
+                try:
+                    await dfs_load_week(season=s, week=w)  # type: ignore
+                except Exception:
+                    pass
+        _scheduler.add_job(lambda: asyncio.create_task(refresh_latest()), CronTrigger(hour=8, minute=10))
+        _scheduler.start()