@@
-RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY", "")
-# Tank01 NFL Fantasy Stats API host
-FANTASY_HOST = os.getenv("RAPIDAPI_FANTASY_HOST", "tank01-fantasy-stats.p.rapidapi.com")
-FANTASY_BASE = f"https://{FANTASY_HOST}"
+RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY", "")
+# Tank01 NFL Fantasy Stats API host (may not have all endpoints we need)
+FANTASY_HOST = os.getenv("RAPIDAPI_FANTASY_HOST", "tank01-fantasy-stats.p.rapidapi.com")
+FANTASY_BASE = f"https://{FANTASY_HOST}"
+# Tank01 NFL Live In-Game Stats host (used for games/box scores)
+STATS_HOST = os.getenv("RAPIDAPI_STATS_HOST", "tank01-nfl-live-in-game-real-time-statistics-nfl.p.rapidapi.com")
+STATS_BASE = f"https://{STATS_HOST}"
@@
 def _fantasy_headers() -> Dict[str, str]:
@@
     return {
         "X-RapidAPI-Key": RAPIDAPI_KEY,
-        "X-RapidAPI-Host": FANTASY_HOST,
+        "X-RapidAPI-Host": FANTASY_HOST,
         "Accept": "application/json",
     }
 
 async def _fantasy_get(endpoint: str, params: Optional[Dict[str, Any]] = None) -> Any:
@@
         except Exception as e:
             raise HTTPException(status_code=500, detail=str(e))
+
+def _stats_headers() -> Dict[str, str]:
+    if not RAPIDAPI_KEY:
+        raise HTTPException(status_code=500, detail="RAPIDAPI_KEY not configured on server")
+    return {
+        "X-RapidAPI-Key": RAPIDAPI_KEY,
+        "X-RapidAPI-Host": STATS_HOST,
+        "Accept": "application/json",
+    }
+
+async def _stats_get_try(endpoints: list[str], params: Optional[Dict[str, Any]] = None) -> Any:
+    """Try multiple endpoint names on the STATS host until one succeeds (status < 400)."""
+    headers = _stats_headers()
+    async with httpx.AsyncClient(timeout=30) as client:
+        last_error = None
+        for ep in endpoints:
+            url = f"{STATS_BASE}/{ep}"
+            try:
+                resp = await client.get(url, headers=headers, params=params or {})
+                if resp.status_code < 400:
+                    return resp.json()
+                last_error = (resp.status_code, resp.text)
+            except Exception as e:
+                last_error = (500, str(e))
+        if last_error:
+            code, msg = last_error
+            raise HTTPException(status_code=code, detail=msg)
+        raise HTTPException(status_code=500, detail="All endpoints failed")
+
+# Games by date (try likely endpoint names)
+@app.get("/api/nfl/games-by-date")
+async def nfl_games_by_date(game_date: str = Query(..., description="YYYYMMDD")):
+    data = await _stats_get_try([
+        "getNFLGamesForDate",
+        "getNFLGamesByDate",
+        "getNFLGames",
+    ], {"gameDate": game_date})
+    return {"success": True, "game_date": game_date, "data": data.get("body", data)}
+
+# Box score for a game (try likely endpoint names)
+@app.get("/api/nfl/boxscore")
+async def nfl_boxscore(game_id: str = Query(..., description="AWY@HOME_YYYYMMDD"), fantasy_points: bool = Query(True)):
+    params = {"gameID": game_id}
+    if fantasy_points:
+        params["fantasyPoints"] = "true"
+    data = await _stats_get_try([
+        "getNFLBoxScore",
+        "getNFLGameBoxScore",
+        "getNFLBoxscores",
+    ], params)
+    return {"success": True, "game_id": game_id, "data": data.get("body", data)}
@@
-    # Only support 2024 Week 1 initial flow unless provided
-    s = int(season) if season else 2024
-    w = int(week) if week else 1
-
-    # Try get player-week stats
-    try:
-        pw = await _fantasy_get("getNFLPlayerWeeklyStats", {"season": s, "week": w})
-        items = pw.get("body", []) if isinstance(pw, dict) else pw
-    except HTTPException as e:
-        items = []
-
-    # Apply very light client-side filtering if keys exist
+    # Only support 2024 Week 1 initial flow unless provided
+    s = int(season) if season else 2024
+    w = int(week) if week else 1
+
+    # Map week to known 2024 dates (Week 1)
+    week_dates = {
+        1: ["20240905", "20240908", "20240909"],
+    }
+
+    items = []
+    dates = week_dates.get(w, [])
+    for d in dates:
+        try:
+            games_resp = await nfl_games_by_date(d)  # type: ignore
+            games = games_resp.get("data", []) if isinstance(games_resp, dict) else []
+        except Exception:
+            games = []
+        # Extract gameIDs
+        game_ids = []
+        for g in games:
+            gid = g.get("gameID") or g.get("gameId") or g.get("game")
+            if not gid:
+                # Try compose from away/home/date if present
+                away = g.get("away") or g.get("awayTeam") or g.get("awayAbv")
+                home = g.get("home") or g.get("homeTeam") or g.get("homeAbv")
+                if away and home:
+                    gid = f"{away}@{home}_{d}"
+            if gid:
+                game_ids.append(gid)
+        # Fetch box scores
+        for gid in game_ids:
+            try:
+                bs = await nfl_boxscore(gid)  # type: ignore
+                body = bs.get("data", {}) if isinstance(bs, dict) else {}
+                # Try common body shapes: a dict with players list or nested by team
+                players = []
+                if isinstance(body, dict):
+                    if "players" in body and isinstance(body["players"], list):
+                        players = body["players"]
+                    elif "home" in body and "away" in body:
+                        # combine rosters
+                        for side in ["home", "away"]:
+                            roster = body.get(side, {}).get("players") or body.get(side, {}).get("roster")
+                            if isinstance(roster, list):
+                                players.extend(roster)
+                if isinstance(players, list):
+                    items.extend(players)
+            except Exception:
+                continue
+
+    # Apply very light filtering if keys exist
     def to_num(x):
         try:
             return float(str(x).replace(",", ""))
         except:
             return None
@@
-        if pos and str(r.get("pos") or r.get("position") or "").upper() != pos.upper():
+        if pos and str(r.get("pos") or r.get("position") or r.get("Pos") or "").upper() != pos.upper():
             continue
-        if team and str(r.get("team") or r.get("teamAbv") or r.get("TEAM") or "").upper() != team.upper():
+        if team and str(r.get("team") or r.get("teamAbv") or r.get("TEAM") or r.get("teamAbv2") or "").upper() != team.upper():
             continue
-        fpts = to_num(r.get("fantasyPoints") or r.get("FPTS"))
-        snaps = to_num(r.get("snaps") or r.get("SnapCount") or r.get("Snaps"))
+        fpts = to_num(r.get("fantasyPoints") or r.get("FPTS") or r.get("fpts"))
+        snaps = to_num(r.get("snaps") or r.get("SnapCount") or r.get("Snaps") or r.get("snapCount"))
         if min_fpts is not None and (fpts is None or fpts < min_fpts):
             continue
         if max_fpts is not None and (fpts is not None and fpts > max_fpts):
             continue
         if min_snaps is not None and (snaps is None or snaps < min_snaps):
             continue
         if max_snaps is not None and (snaps is not None and snaps > max_snaps):
             continue
         filtered.append(r)
@@
     return {"items": page_items, "count": len(filtered), "season": s, "week": w}