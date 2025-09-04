@@
 async def scrape_leaders_playwright(season: int, week: int) -> List[Dict]:
-    rows: List[Dict] = []
-    async with async_playwright() as p:
-        browser = await p.chromium.launch(headless=True)
-        page = await browser.new_page()
-        await page.goto(LEADERS_URL, wait_until="domcontentloaded")
-        # Filter UI interactions - may require refinement after first live run
-        try:
-            await page.get_by_text("Game", exact=True).click(timeout=10000)
-            await page.get_by_text("2024 Regular Season").click(timeout=10000)
-            await page.get_by_text(f"{season} Regular Season").click(timeout=10000)
-            await page.get_by_text("Week 1").click(timeout=10000)
-            await page.get_by_text(f"Week {week}").click(timeout=10000)
-            await page.get_by_text("Week 18").click(timeout=10000)
-            await page.get_by_text(f"Week {week}").click(timeout=10000)
-            await page.get_by_text("Apply Filters").click(timeout=10000)
-            await page.wait_for_timeout(1200)
-        except Exception:
-            # Even if selectors fail, still attempt parse of current page
-            pass
-
-        page_index = 1
-        while True:
-            html = await page.content()
-            page_rows = parse_leaders_table_sync(html, season, week)
-            if page_rows:
-                rows.extend(page_rows)
-            # Try next page
-            next_btn = page.locator("a:has-text('Next')")
-            if await next_btn.count() == 0 or not await next_btn.is_enabled():
-                break
-            if page_index >= MAX_PAGES:
-                break
-            await next_btn.click(force=True)
-            await page.wait_for_timeout(600)
-            page_index += 1
-        await browser.close()
-    return rows
+    rows: List[Dict] = []
+    async with async_playwright() as p:
+        browser = await p.chromium.launch(headless=True)
+        page = await browser.new_page()
+        await page.goto(LEADERS_URL, wait_until="domcontentloaded")
+
+        # Apply filters using visible text (robust selectors). Ignore failures and parse default page.
+        try:
+            await page.get_by_text("Game", exact=True).click(timeout=6000)
+            # Season selection
+            await page.get_by_text("2024 Regular Season").click(timeout=6000)
+            await page.get_by_text(f"{season} Regular Season").click(timeout=6000)
+            # Week from / to
+            await page.get_by_text("Week 1").click(timeout=6000)
+            await page.get_by_text(f"Week {week}").click(timeout=6000)
+            await page.get_by_text("Week 18").click(timeout=6000)
+            await page.get_by_text(f"Week {week}").click(timeout=6000)
+            await page.get_by_text("Apply Filters").click(timeout=6000)
+            await page.wait_for_timeout(1500)
+        except Exception:
+            pass
+
+        async def extract_current_table() -> List[Dict]:
+            # Find the table whose header row contains 'Player'
+            tbls = page.locator("table")
+            target = None
+            count = await tbls.count()
+            for i in range(count):
+                ths = await tbls.nth(i).locator("thead tr").last.locator("th").all_inner_texts()
+                joined = "|".join([t.strip() for t in ths])
+                if "Player" in joined:
+                    target = tbls.nth(i)
+                    headers = [t.strip() for t in ths]
+                    break
+            if target is None:
+                return []
+            body_rows = target.locator("tbody tr")
+            rcount = await body_rows.count()
+            extracted: List[Dict] = []
+            for r in range(rcount):
+                tds = body_rows.nth(r).locator("td")
+                cells = await tds.all_inner_texts()
+                # Map by index with fallback by header text
+                def g(idx: int) -> str:
+                    return cells[idx].strip() if idx < len(cells) else ""
+                # Common indices with best-effort detection
+                player = g(0) or (await body_rows.nth(r).locator("td").first.inner_text()).strip()
+                pos = g(1)
+                date = g(4)
+                team = g(5)
+                opp = g(6)
+                fpts = g(7)
+                snaps = g(8)
+                # After snaps: rushing 3, then passing/receiving 4
+                rush_att = g(9)
+                rush_yds = g(10)
+                rush_td = g(11)
+                c12 = g(12)
+                c13 = g(13)
+                c14 = g(14)
+                c15 = g(15)
+                # Interpret last 4 based on position
+                if pos == "QB":
+                    pass_att = c12
+                    pass_comp = c13  # not stored but could derive C/A later
+                    pass_yds = c14
+                    pass_td = c15
+                    tgt = 0
+                    rec = 0
+                    rec_yds = 0
+                    rec_td = 0
+                else:
+                    pass_att = None
+                    pass_comp = None
+                    pass_yds = None
+                    pass_td = None
+                    tgt = c12
+                    rec = c13
+                    rec_yds = c14
+                    rec_td = c15
+
+                def fnum(s):
+                    try:
+                        return float(str(s).replace(",", "").strip())
+                    except Exception:
+                        return None
+
+                row = {
+                    "_id": str(uuid4()),
+                    "Season": str(season),
+                    "Week": str(week),
+                    "Player": player or None,
+                    "Pos": pos or None,
+                    "DATE": date or None,
+                    "TEAM": team or None,
+                    "OPP": opp or None,
+                    "FPTS": fnum(fpts),
+                    "Snaps": fnum(snaps),
+                    "RushAtt": fnum(rush_att),
+                    "RushYds": fnum(rush_yds),
+                    "RushTD": fnum(rush_td),
+                    "Tgt": fnum(tgt),
+                    "Rec": fnum(rec),
+                    "RecYds": fnum(rec_yds),
+                    "RecTD": fnum(rec_td),
+                    "PassAtt": fnum(pass_att),
+                    "PassYds": fnum(pass_yds),
+                    "PassTD": fnum(pass_td),
+                }
+                # Require at least Player and TEAM to be non-empty
+                if row["Player"] and row["TEAM"]:
+                    extracted.append(row)
+            return extracted
+
+        page_index = 1
+        while True:
+            page_rows = await extract_current_table()
+            rows.extend(page_rows)
+            # Next page if button exists
+            next_btn = page.locator("a:has-text('Next')")
+            if await next_btn.count() == 0 or not await next_btn.is_enabled():
+                break
+            if page_index >= MAX_PAGES:
+                break
+            await next_btn.click(force=True)
+            await page.wait_for_timeout(800)
+            page_index += 1
+        await browser.close()
+    return rows
@@
 def parse_leaders_table_sync(html: str, season: int, week: int) -> List[Dict]:
@@
     return out