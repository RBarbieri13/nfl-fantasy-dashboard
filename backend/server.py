@@
 async def upsert_many(col, docs: List[Dict[str, Any]], keys: List[str]):
@@
     return len(docs)
 
 @app.post("/api/nflverse/bootstrap")
 async def nflverse_bootstrap():
@@
     return {"status": "ok", "inserted_or_updated": {"box_scores": c1, "snap_counts": c2}}
+
+@app.post("/api/nflverse/load_week")
+async def nflverse_load_week(season: int = Body(2025), week: int = Body(1)):
+    """Load a single season/week (weekly data + snap counts) into Mongo."""
+    if import_weekly_data is None:
+        raise HTTPException(status_code=500, detail="nfl-data-py not installed")
+    db = await get_db()
+    # Weekly data for the specific week
+    df_weekly: pd.DataFrame = import_weekly_data(years=[season])
+    df_weekly = df_weekly[(df_weekly["season"] == season) & (df_weekly["week"] == week)]
+    box_docs: List[Dict[str, Any]] = []
+    for _, r in df_weekly.iterrows():
+        doc = {
+            "PlayerID": _norm_str(r.get("player_id") or r.get("gsis_id") or r.get("p_id")),
+            "Player": _norm_str(r.get("player_name") or r.get("player_display_name") or r.get("name")),
+            "Pos": _norm_str(r.get("position") or r.get("pos")),
+            "Season": _norm_str(r.get("season")),
+            "Week": _norm_str(r.get("week")),
+            "DATE": _norm_str(r.get("game_date") or r.get("gameday") or r.get("game_date_time")),
+            "TEAM": _norm_str(r.get("recent_team") or r.get("team") or r.get("team_abbr")),
+            "OPP": _norm_str(r.get("opponent_team") or r.get("opponent") or r.get("opp_team")),
+            "FPTS": _num(r.get("fantasy_points_ppr") or r.get("fantasy_points")),
+            "Snaps": None,
+            "RushAtt": _num(r.get("rush_attempts")),
+            "RushYds": _num(r.get("rushing_yards") or r.get("rush_yards")),
+            "RushTD": _num(r.get("rushing_tds")),
+            "Tgt": _num(r.get("targets")),
+            "Rec": _num(r.get("receptions")),
+            "RecYds": _num(r.get("receiving_yards")),
+            "RecTD": _num(r.get("receiving_tds")),
+            "PassAtt": _num(r.get("attempts") or r.get("passing_attempts")),
+            "PassYds": _num(r.get("passing_yards")),
+            "PassTD": _num(r.get("passing_tds")),
+            "INT": _num(r.get("interceptions")),
+        }
+        box_docs.append(doc)
+    c1 = await upsert_many(db.nflverse_box_scores, box_docs, ["Season", "Week", "Player", "TEAM"])
+
+    # Snap counts for the specific week (if available)
+    c2 = 0
+    if import_snap_counts is not None:
+        df_snaps: pd.DataFrame = import_snap_counts(years=[season])
+        df_snaps = df_snaps[(df_snaps["season"] == season) & (df_snaps["week"] == week)]
+        snap_docs: List[Dict[str, Any]] = []
+        for _, r in df_snaps.iterrows():
+            snap_docs.append({
+                "PlayerID": _norm_str(r.get("player_id") or r.get("gsis_id") or r.get("p_id")),
+                "Player": _norm_str(r.get("player")) or _norm_str(r.get("player_name")),
+                "Season": _norm_str(r.get("season")),
+                "Week": _norm_str(r.get("week")),
+                "TEAM": _norm_str(r.get("team")) or _norm_str(r.get("team_abbr")),
+                "Snaps": _num(r.get("offense_snaps") or r.get("offense_pct")),
+            })
+        c2 = await upsert_many(db.nflverse_snap_counts, snap_docs, ["Season", "Week", "PlayerID", "TEAM"])
+
+    return {"status": "ok", "season": season, "week": week, "inserted_or_updated": {"box_scores": c1, "snap_counts": c2}}