@@
 async def get_db():
@@
         await _db.nflverse_box_scores.create_index([
             ("Season", 1), ("Week", 1), ("PlayerID", 1), ("TEAM", 1)
         ], name="box_idx")
         await _db.nflverse_snap_counts.create_index([
             ("Season", 1), ("Week", 1), ("PlayerID", 1), ("TEAM", 1)
         ], name="snap_idx")
+        await _db.dfs_salaries.create_index([
+            ("Season", 1), ("Week", 1), ("Player", 1), ("TEAM", 1)
+        ], name="dfs_idx")
     return _db
@@
 async def _stats_get_try(endpoints: List[str], params: Optional[Dict[str, Any]] = None) -> Any:
@@
         raise HTTPException(status_code=500, detail="All endpoints failed")
+
+# ---------------- DFS (Tank01) Ingestion ----------------
+
+def _dfs_headers() -> Dict[str, str]:
+    if not RAPIDAPI_KEY:
+        raise HTTPException(status_code=500, detail="RAPIDAPI_KEY not configured on server")
+    return {
+        "X-RapidAPI-Key": RAPIDAPI_KEY,
+        "X-RapidAPI-Host": STATS_HOST,
+        "Accept": "application/json",
+    }
+
+async def _dfs_get_for_date(date_str_yyyymmdd: str) -> Any:
+    url = f"{STATS_BASE}/getNFLDFS"
+    headers = _dfs_headers()
+    params = {"date": date_str_yyyymmdd}
+    async with httpx.AsyncClient(timeout=30) as client:
+        resp = await client.get(url, headers=headers, params=params)
+        resp.raise_for_status()
+        data = resp.json()
+        return data.get("body", data)
+
+def _is_offensive_pos(pos: Optional[str]) -> bool:
+    if not pos:
+        return False
+    p = str(pos).upper()
+    # Include only standard offensive DFS positions; exclude linemen and K/DST
+    return p in {"QB", "RB", "WR", "TE"}
+
+def _norm_name(n: Optional[str]) -> Optional[str]:
+    if not n:
+        return None
+    return str(n).strip()
+
+@app.post("/api/dfs/load_week")
+async def dfs_load_week(season: int = Body(...), week: int = Body(...)):
+    """Load DFS salaries for a given season/week using Tank01 getNFLDFS by the game dates found in box scores."""
+    db = await get_db()
+    # Find distinct dates in box scores for this season/week
+    q = {"Season": str(season), "Week": str(week)}
+    dates_cur = db.nflverse_box_scores.find(q, {"DATE": 1}).limit(10000)
+    dates_set = set()
+    async for r in dates_cur:
+        d = r.get("DATE")
+        if not d:
+            continue
+        # Normalize to YYYYMMDD
+        ds = str(d)
+        if len(ds) >= 10 and ds[4] == '-' and ds[7] == '-':
+            ymd = ds[:4] + ds[5:7] + ds[8:10]
+            dates_set.add(ymd)
+        elif len(ds) == 8:
+            dates_set.add(ds)
+    if not dates_set:
+        return {"status": "ok", "season": season, "week": week, "inserted_or_updated": 0, "message": "No dates found in box scores"}
+
+    total = 0
+    for ymd in sorted(dates_set):
+        try:
+            dfs_payload = await _dfs_get_for_date(ymd)
+        except httpx.HTTPStatusError as e:
+            # Continue other dates
+            continue
+        # Parse DFS entries
+        entries = []
+        if isinstance(dfs_payload, dict) and "players" in dfs_payload and isinstance(dfs_payload["players"], list):
+            entries = dfs_payload["players"]
+        elif isinstance(dfs_payload, list):
+            entries = dfs_payload
+
+        for ent in entries:
+            name = _norm_name(ent.get("playerName") or ent.get("name") or ent.get("fullName"))
+            pos = ent.get("pos") or ent.get("position")
+            team = ent.get("team") or ent.get("teamAbv") or ent.get("teamTricode")
+            # Salary fields (varies): salary, dkSalary, dk, etc.
+            sal_raw = ent.get("salary") or ent.get("dkSalary") or ent.get("DKSalary") or ent.get("dk") or ent.get("$")
+            try:
+                salary = float(str(sal_raw).replace(",", "")) if sal_raw is not None else None
+            except Exception:
+                salary = None
+            if not (_is_offensive_pos(pos) and name and team and salary is not None):
+                continue
+            doc = {
+                "Season": str(season),
+                "Week": str(week),
+                "DATE": ymd,
+                "Player": name,
+                "TEAM": str(team).upper(),
+                "Pos": str(pos).upper() if pos else None,
+                "DKSalary": salary,
+            }
+            # Upsert by Season/Week/Player/TEAM
+            await db.dfs_salaries.update_one({
+                "Season": doc["Season"],
+                "Week": doc["Week"],
+                "Player": doc["Player"],
+                "TEAM": doc["TEAM"],
+            }, {"$set": doc}, upsert=True)
+            total += 1
+    return {"status": "ok", "season": season, "week": week, "inserted_or_updated": total}
@@
 async def data_aggregate(
@@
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
+        # Join DFS salary by Season/Week/Player/TEAM
+        dfs = await db.dfs_salaries.find_one({
+            "Season": r.get("Season"),
+            "Week": r.get("Week"),
+            "Player": r.get("Player"),
+            "TEAM": r.get("TEAM"),
+        })
+        if dfs and dfs.get("DKSalary") is not None:
+            r["DKSalary"] = dfs.get("DKSalary")
         # Remove Mongo _id for clean JSON
         if "_id" in r:
             r["_id"] = str(r["_id"])  # keep as string if needed by UI
 
     return {"items": items, "count": total, "season": season, "week": week}