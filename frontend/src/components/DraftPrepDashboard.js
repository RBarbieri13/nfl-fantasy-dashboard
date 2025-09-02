import React, { useMemo, useState, useEffect } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import * as Dialog from "@radix-ui/react-dialog";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

function parseDraftContent(raw) {
  if (!raw || typeof raw !== "string") return { sections: [], meta: {} };
  const lines = raw.split(/\r?\n/).map((l) => l.trim());
  const sections = [];
  let currentH2 = null;
  let currentH3 = null;
  const pushPara = (container, text) => {
    if (!text) return;
    container.items = container.items || [];
    container.items.push(text.replace(/^—\s*/, ""));
  };
  const leagueConfig = {
    scoring: "PPR",
    superflex: true,
    lineup: { QB: 1, WR: 2, RB: 2, TE: 1, WRT: 2, SUPER_FLEX: 1, DEF: 1, BENCH: 7 },
  };
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i]; if (!line) continue;
    if (/^\[H2\]\s*/i.test(line)) {
      const title = line.replace(/^\[H2\]\s*/i, "").trim();
      currentH2 = { title, subsections: [], items: [] };
      sections.push(currentH2); currentH3 = null; continue;
    }
    if (/^\[H3\]\s*/i.test(line)) {
      const title = line.replace(/^\[H3\]\s*/i, "").trim();
      currentH3 = { title, items: [] }; currentH2 = currentH2 || { title: "Untitled", subsections: [], items: [] };
      currentH2.subsections.push(currentH3); continue;
    }
    if (currentH3) pushPara(currentH3, line.replace(/^\[NOTE\]|\[\/NOTE\]/gi, "").trim());
    else if (currentH2) pushPara(currentH2, line.replace(/^\[NOTE\]|\[\/NOTE\]/gi, "").trim());
  }
  const remainingPicks = [];
  lines.forEach((l) => { const m = l.match(/^R(\d+)\s*[\u2192\-\>]+\s*\((\d+)\)/i); if (m) remainingPicks.push({ round: Number(m[1]), overall: Number(m[2]) }); });
  const keepers = []; let currentTeam = null;
  lines.forEach((l) => {
    if (/Team Keepers/i.test(l)) return;
    const teamMatch = l.match(/^(Danes Dazzling Dores|LadyA|Don’t beat me I’m disabled|Don't beat me I'm disabled|Ryan’s Team|Rory’s Red Rocket|Cha Cha Wambo.*|Andrew’s Amazing Team|Rock Goronsky’s Team|PHILLYPHILLY|The Silver Bullets|C be on C Ma Pu|Dongrey Blonga)$/);
    if (teamMatch) { currentTeam = teamMatch[1]; return; }
    const km = l.match(/R(\d+)\s*\((\d+)\)\s*([^\(]+)\(([^•\)]+)\s*•\s*([A-Z]{2,})\)/i);
    if (km && currentTeam) {
      keepers.push({ team: currentTeam, round: Number(km[1]), overall: Number(km[2]), player: km[3].trim(), nflTeam: km[4].trim(), pos: km[5].trim() });
    }
  });
  return { sections, meta: { remainingPicks, keepers, leagueConfig } };
}

export function DraftPrepDashboard() {
  const qc = useQueryClient();
  const [importOpen, setImportOpen] = useState(false);
  const [rawInput, setRawInput] = useState("");
  const [exporting, setExporting] = useState(false);
  const [versionsOpen, setVersionsOpen] = useState(false);
  const [versions, setVersions] = useState([]);

  const { data, isLoading, error } = useQuery({
    queryKey: ["draftprep"],
    queryFn: async () => {
      const res = await fetch(`${BACKEND_URL}/api/draftprep`);
      if (!res.ok) throw new Error("Failed to fetch draft prep");
      return res.json();
    },
  });

  const saveMutation = useMutation({
    mutationFn: async (payload) => {
      const res = await fetch(`${BACKEND_URL}/api/draftprep`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      if (!res.ok) throw new Error("Failed to save draft prep");
      return res.json();
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ["draftprep"] }),
  });

  const patchMutation = useMutation({
    mutationFn: async (payload) => {
      const res = await fetch(`${BACKEND_URL}/api/draftprep/update`, { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      if (!res.ok) throw new Error("Failed to update");
      return res.json();
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ["draftprep"] }),
  });

  const content = data?.content || { sections: [], meta: {} };
  const sections = content.sections || [];
  const meta = content.meta || {};
  const depthCharts = content.depthCharts || [];

  const tabs = useMemo(() => [
    { key: "league", label: "League Hub" },
    { key: "board", label: "Draft Board" },
    { key: "pickplan", label: "My Team: Pick Plan" },
    { key: "values", label: "Values & Sleepers" },
    { key: "adp", label: "ADP Risers/Fallers" },
    { key: "avoid", label: "Players to Avoid" },
    { key: "opponents", label: "Opponent Tendencies" },
    { key: "stacks", label: "Stacks & Correlation" },
    { key: "depth", label: "Depth Charts" },
    { key: "platform", label: "Platform ADP Gaps" },
    { key: "risk", label: "Risk Matrix" },
    { key: "day", label: "Draft Day Mode" },
  ], []);

  const handleImport = () => {
    const parsed = parseDraftContent(rawInput);
    saveMutation.mutate({ raw: rawInput, content: parsed, leagueConfig: parsed.meta.leagueConfig });
    setImportOpen(false); setRawInput("");
  };

  const fetchVersions = async () => {
    try {
      const r = await fetch(`${BACKEND_URL}/api/draftprep/versions`);
      if (!r.ok) { setVersions([]); return; }
      const text = await r.text();
      const j = text ? JSON.parse(text) : { versions: [] };
      setVersions(j.versions || []);
    } catch (e) {
      setVersions([]);
    }
  };

  const restoreVersion = async (id) => {
    const r = await fetch(`${BACKEND_URL}/api/draftprep/restore?version_id=${id}`, { method: "POST" });
    if (!r.ok) return; await qc.invalidateQueries({ queryKey: ["draftprep"] }); setVersionsOpen(false);
  };

  const exportJSON = async () => {
    setExporting(true);
    try {
      const r = await fetch(`${BACKEND_URL}/api/draftprep/export`);
      const j = await r.json();
      const blob = new Blob([JSON.stringify(j, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a"); a.href = url; a.download = `draftprep_export_${Date.now()}.json`; a.click(); URL.revokeObjectURL(url);
    } finally { setExporting(false); }
  };

  const leagueLine = (k, v) => (<div className="flex justify-between text-sm py-0.5"><span className="text-gray-600">{k}</span><span className="font-mono">{String(v)}</span></div>);

  // Derived helper: ADP Gaps and Risk Matrix from content
  const platformGaps = content.platformGaps || [];
  const riskMatrix = content.risk || [];

  // Depth chart editor state (simple inline add)
  const [newDC, setNewDC] = useState({ team: "", QB: [], RB: [], WR: [], TE: [], Notes: "" });
  const addDepthChart = () => {
    const next = [...(depthCharts || []), newDC];
    patchMutation.mutate({ depthCharts: next });
    setNewDC({ team: "", QB: [], RB: [], WR: [], TE: [], Notes: "" });
  };

  useEffect(() => { if (versionsOpen) fetchVersions(); }, [versionsOpen]);

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="mx-auto px-3 py-3 max-w-[98vw]">
        <div className="flex items-center justify-between mb-3">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Draft Prep</h1>
            <p className="text-sm text-gray-600">League-aware, draft‑day toolkit</p>
          </div>
          <div className="flex items-center gap-2">
            <button onClick={() => setVersionsOpen(true)} className="px-3 py-1.5 border rounded text-sm">Versions</button>
            <button onClick={exportJSON} className="px-3 py-1.5 border rounded text-sm" disabled={exporting}>{exporting ? "Exporting…" : "Export JSON"}</button>
            <Dialog.Root open={importOpen} onOpenChange={setImportOpen}>
              <Dialog.Trigger className="px-3 py-1.5 bg-blue-600 text-white rounded-md text-sm hover:bg-blue-700">Paste / Import</Dialog.Trigger>
              <Dialog.Portal>
                <Dialog.Overlay className="fixed inset-0 bg-black/40" />
                <Dialog.Content className="fixed left-1/2 top-10 -translate-x-1/2 w-[960px] max-w-[95vw] rounded-lg bg-white shadow-xl border p-4">
                  <Dialog.Title className="text-lg font-semibold mb-2">Paste your content block</Dialog.Title>
                  <textarea value={rawInput} onChange={(e)=>setRawInput(e.target.value)} className="w-full h-72 border rounded p-2 font-mono text-[12px]" placeholder="Paste your Draft Playbook here..." />
                  <div className="mt-3 flex justify-end gap-2">
                    <Dialog.Close className="px-3 py-1.5 rounded border">Cancel</Dialog.Close>
                    <button onClick={handleImport} className="px-3 py-1.5 bg-green-600 text-white rounded hover:bg-green-700" disabled={saveMutation.isPending}>Import & Save</button>
                  </div>
                </Dialog.Content>
              </Dialog.Portal>
            </Dialog.Root>
          </div>
        </div>

        {/* Left sticky nav */}
        <div className="flex">
          <div className="w-48 flex-none sticky top-2">
            <div className="bg-white border rounded-md overflow-hidden">
              {tabs.map((t) => (
                <a key={t.key} href={`#${t.key}`} className="block px-3 py-2 text-sm hover:bg-gray-50 border-b last:border-b-0">{t.label}</a>
              ))}
            </div>
          </div>

          <div className="flex-1 ml-3">
            {/* League Hub */}
            <section id="league" className="mb-6 bg-white rounded-md border">
              <div className="px-3 py-2 border-b font-semibold">League Hub</div>
              <div className="p-3 grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="rounded border p-3">
                  <div className="text-xs uppercase text-gray-500 mb-2">Scoring / Toggles</div>
                  {leagueLine("Scoring", meta.leagueConfig?.scoring || "PPR")}
                  {leagueLine("Superflex", meta.leagueConfig?.superflex ? "Yes" : "No")}
                  <div className="mt-3 text-xs text-gray-500">Edit</div>
                  <div className="flex items-center gap-2 mt-1">
                    <select className="border rounded px-2 py-1 text-sm" value={meta.leagueConfig?.scoring || "PPR"} onChange={(e)=>patchMutation.mutate({ leagueConfig: { ...(meta.leagueConfig||{}), scoring: e.target.value }})}>
                      <option value="PPR">PPR</option>
                      <option value="Half-PPR">Half-PPR</option>
                      <option value="Standard">Standard</option>
                    </select>
                    <label className="text-sm flex items-center gap-1"><input type="checkbox" checked={!!meta.leagueConfig?.superflex} onChange={(e)=>patchMutation.mutate({ leagueConfig: { ...(meta.leagueConfig||{}), superflex: e.target.checked }})} /> Superflex</label>
                  </div>
                </div>
                <div className="rounded border p-3">
                  <div className="text-xs uppercase text-gray-500 mb-2">Starters</div>
                  {Object.entries(meta.leagueConfig?.lineup || {}).map(([k,v]) => leagueLine(k, v))}
                  <div className="mt-2 grid grid-cols-2 gap-1">
                    {Object.keys(meta.leagueConfig?.lineup||{}).map((slot)=> (
                      <div key={slot} className="flex items-center justify-between text-sm gap-2">
                        <span className="text-gray-600">{slot}</span>
                        <input type="number" className="w-16 border rounded px-2 py-0.5 text-sm" value={meta.leagueConfig?.lineup?.[slot]||0} onChange={(e)=>{
                          const val = Math.max(0, parseInt(e.target.value||"0",10));
                          patchMutation.mutate({ leagueConfig: { ...(meta.leagueConfig||{}), lineup: { ...(meta.leagueConfig?.lineup||{}), [slot]: val } } });
                        }} />
                      </div>
                    ))}
                  </div>
                </div>
                <div className="rounded border p-3">
                  <div className="text-xs uppercase text-gray-500 mb-2">Remaining Picks</div>
                  {(meta.remainingPicks || []).sort((a,b)=>a.round-b.round).map((p)=> (
                    <div key={p.round} className="flex justify-between text-sm"><span>R{p.round}</span><span className="font-mono">#{p.overall}</span></div>
                  ))}
                  {(!meta.remainingPicks || meta.remainingPicks.length===0) && (<div className="text-sm text-gray-500">Paste to populate</div>)}
                </div>
              </div>
            </section>

            {/* Draft Board */}
            <section id="board" className="mb-6 bg-white rounded-md border">
              <div className="px-3 py-2 border-b font-semibold">Draft Board: Team Keepers</div>
              <div className="p-3 overflow-x-auto">
                <table className="min-w-[760px] w-full text-sm">
                  <thead>
                    <tr className="text-left text-gray-600 border-b">
                      <th className="py-1">Team</th><th className="py-1">Round</th><th className="py-1">Overall</th><th className="py-1">Player</th><th className="py-1">NFL</th><th className="py-1">Pos</th>
                    </tr>
                  </thead>
                  <tbody>
                    {(meta.keepers || []).map((k, idx) => (
                      <tr key={idx} className="border-b last:border-b-0">
                        <td className="py-1">{k.team}</td>
                        <td className="py-1">R{k.round}</td>
                        <td className="py-1">{k.overall}</td>
                        <td className="py-1">{k.player}</td>
                        <td className="py-1">{k.nflTeam}</td>
                        <td className="py-1">{k.pos}</td>
                      </tr>
                    ))}
                    {(!meta.keepers || meta.keepers.length===0) && (
                      <tr><td colSpan={6} className="py-2 text-gray-500">Paste to populate keepers</td></tr>
                    )}
                  </tbody>
                </table>
              </div>
            </section>

            {/* My Team: Pick Plan */}
            <section id="pickplan" className="mb-6 bg-white rounded-md border">
              <div className="px-3 py-2 border-b font-semibold">My Team: Draft Plan by Pick</div>
              <div className="p-3 grid md:grid-cols-2 gap-3">
                {(sections.filter(s => /Draft Plan|Round\s+\d+/.test(s.title)).length ? sections.filter(s => /Draft Plan|Round\s+\d+/.test(s.title)) : sections).slice(0,4).map((s, idx) => (
                  <div key={idx} className="rounded border p-3">
                    <div className="font-semibold mb-1">{s.title}</div>
                    <ul className="list-disc ml-5 text-sm text-gray-800 space-y-1">
                      {(s.items||[]).map((it,i)=>(<li key={i}>{it}</li>))}
                    </ul>
                  </div>
                ))}
                {!sections.length && <div className="text-sm text-gray-500">Paste to populate</div>}
              </div>
            </section>

            {/* Values & other content tabs */}
            {["values","adp","avoid","opponents","stacks","platform","risk"].map((key) => (
              <section id={key} key={key} className="mb-6 bg-white rounded-md border">
                <div className="px-3 py-2 border-b font-semibold">{tabs.find(t=>t.key===key)?.label}</div>
                <div className="p-3 grid md:grid-cols-2 gap-3">
                  {sections.filter((s) => s.title.toLowerCase().includes(tabs.find(t=>t.key===key)?.label.split(" ")[0].toLowerCase())).map((s, si) => (
                    <div key={si} className="rounded border p-3">
                      <div className="font-semibold mb-1">{s.title}</div>
                      {s.items?.length ? (
                        <ul className="list-disc ml-5 text-sm text-gray-800 space-y-1">{s.items.map((it, i) => (<li key={i}>{it}</li>))}</ul>
                      ) : null}
                      {s.subsections?.map((ss, j) => (
                        <div key={j} className="mt-2">
                          <div className="text-xs uppercase text-gray-500 mb-1">{ss.title}</div>
                          <ul className="list-disc ml-5 text-sm text-gray-800 space-y-1">{(ss.items || []).map((it, k) => (<li key={k}>{it}</li>))}</ul>
                        </div>
                      ))}
                    </div>
                  ))}
                  {!sections.length && <div className="text-sm text-gray-500">Paste content to populate</div>}
                </div>
              </section>
            ))}

            {/* Depth Charts full feature: table + inline add */}
            <section id="depth" className="mb-6 bg-white rounded-md border">
              <div className="px-3 py-2 border-b font-semibold">Depth Charts</div>
              <div className="p-3">
                <div className="overflow-x-auto">
                  <table className="min-w-[900px] w-full text-sm">
                    <thead>
                      <tr className="text-left text-gray-600 border-b">
                        <th className="py-1">Team</th>
                        <th className="py-1">QB</th>
                        <th className="py-1">RB</th>
                        <th className="py-1">WR</th>
                        <th className="py-1">TE</th>
                        <th className="py-1">Notes</th>
                      </tr>
                    </thead>
                    <tbody>
                      {(depthCharts || []).map((row, idx) => (
                        <tr key={idx} className="border-b last:border-b-0 align-top">
                          <td className="py-1 font-medium">{row.team}</td>
                          <td className="py-1 whitespace-pre-wrap">{(row.QB||[]).join(", ")}</td>
                          <td className="py-1 whitespace-pre-wrap">{(row.RB||[]).join(", ")}</td>
                          <td className="py-1 whitespace-pre-wrap">{(row.WR||[]).join(", ")}</td>
                          <td className="py-1 whitespace-pre-wrap">{(row.TE||[]).join(", ")}</td>
                          <td className="py-1 whitespace-pre-wrap text-gray-600">{row.Notes||""}</td>
                        </tr>
                      ))}
                      {(!depthCharts || depthCharts.length===0) && (
                        <tr><td colSpan={6} className="py-2 text-gray-500">Use the form below to add depth charts or paste a version that includes them.</td></tr>
                      )}
                    </tbody>
                  </table>
                </div>
                {/* Inline add form */}
                <div className="mt-4 p-3 rounded border bg-gray-50">
                  <div className="text-sm font-semibold mb-2">Add / Update Depth Chart</div>
                  <div className="grid md:grid-cols-3 gap-2">
                    <input className="border rounded px-2 py-1 text-sm" placeholder="Team (e.g., SF)" value={newDC.team} onChange={(e)=>setNewDC({...newDC, team: e.target.value})} />
                    <input className="border rounded px-2 py-1 text-sm" placeholder="QB (comma-separated)" value={newDC.QB.join(", ")} onChange={(e)=>setNewDC({...newDC, QB: e.target.value.split(",").map(s=>s.trim()).filter(Boolean)})} />
                    <input className="border rounded px-2 py-1 text-sm" placeholder="RB (comma-separated)" value={newDC.RB.join(", ")} onChange={(e)=>setNewDC({...newDC, RB: e.target.value.split(",").map(s=>s.trim()).filter(Boolean)})} />
                    <input className="border rounded px-2 py-1 text-sm" placeholder="WR (comma-separated)" value={newDC.WR.join(", ")} onChange={(e)=>setNewDC({...newDC, WR: e.target.value.split(",").map(s=>s.trim()).filter(Boolean)})} />
                    <input className="border rounded px-2 py-1 text-sm" placeholder="TE (comma-separated)" value={newDC.TE.join(", ")} onChange={(e)=>setNewDC({...newDC, TE: e.target.value.split(",").map(s=>s.trim()).filter(Boolean)})} />
                    <input className="border rounded px-2 py-1 text-sm" placeholder="Notes (optional)" value={newDC.Notes} onChange={(e)=>setNewDC({...newDC, Notes: e.target.value})} />
                  </div>
                  <div className="mt-2 flex justify-end"><button onClick={addDepthChart} className="px-3 py-1.5 bg-blue-600 text-white rounded text-sm">Add Row</button></div>
                </div>
              </div>
            </section>

            {/* Risk Matrix and ADP Gaps simple tables (full features stub) */}
            <section id="risk" className="mb-6 bg-white rounded-md border">
              <div className="px-3 py-2 border-b font-semibold">Risk Matrix</div>
              <div className="p-3 overflow-x-auto">
                <table className="min-w-[700px] w-full text-sm">
                  <thead><tr className="text-left text-gray-600 border-b"><th className="py-1">Player</th><th className="py-1">Risk</th><th className="py-1">Reason</th><th className="py-1">Mitigation</th></tr></thead>
                  <tbody>
                    {(riskMatrix || []).map((r, idx)=>(
                      <tr key={idx} className="border-b last:border-b-0"><td className="py-1">{r.player}</td><td className="py-1">{r.level}</td><td className="py-1">{r.reason}</td><td className="py-1">{r.mitigation}</td></tr>
                    ))}
                    {(!riskMatrix || riskMatrix.length===0) && (<tr><td colSpan={4} className="py-2 text-gray-500">Paste risk list later or populate here.</td></tr>)}
                  </tbody>
                </table>
              </div>
            </section>

            <section id="platform" className="mb-6 bg-white rounded-md border">
              <div className="px-3 py-2 border-b font-semibold">Platform ADP Gaps</div>
              <div className="p-3 overflow-x-auto">
                <table className="min-w-[800px] w-full text-sm">
                  <thead><tr className="text-left text-gray-600 border-b"><th className="py-1">Player</th><th className="py-1">Pos</th><th className="py-1">ESPN</th><th className="py-1">Yahoo</th><th className="py-1">Sleeper</th><th className="py-1">CBS</th><th className="py-1">Delta Note</th></tr></thead>
                  <tbody>
                    {(platformGaps || []).map((g, idx)=>(
                      <tr key={idx} className="border-b last:border-b-0"><td className="py-1">{g.player}</td><td className="py-1">{g.pos}</td><td className="py-1">{g.espn}</td><td className="py-1">{g.yahoo}</td><td className="py-1">{g.sleeper}</td><td className="py-1">{g.cbs}</td><td className="py-1">{g.note}</td></tr>
                    ))}
                    {(!platformGaps || platformGaps.length===0) && (<tr><td colSpan={7} className="py-2 text-gray-500">Add platform gaps via Patch (Edit coming soon).</td></tr>)}
                  </tbody>
                </table>
              </div>
            </section>

            {/* Draft Day Mode */}
            <section id="day" className="mb-6 bg-white rounded-md border">
              <div className="px-3 py-2 border-b font-semibold">Draft Day Mode</div>
              <div className="p-3 grid md:grid-cols-3 gap-3">
                <div className="rounded border p-3">
                  <div className="text-xs uppercase text-gray-500 mb-2">On The Clock: Picks</div>
                  {(meta.remainingPicks || []).sort((a,b)=>a.round-b.round).map((p)=> (
                    <div key={p.round} className="flex justify-between text-sm py-0.5"><span className="font-semibold">Round {p.round}</span><span className="font-mono">#{p.overall}</span></div>
                  ))}
                </div>
                <div className="rounded border p-3 md:col-span-2">
                  <div className="text-xs uppercase text-gray-500 mb-2">Live Notes</div>
                  <textarea className="w-full h-40 border rounded p-2 text-sm" placeholder="Type quick notes / pivots here (local only)…" />
                </div>
              </div>
            </section>
          </div>
        </div>

        {/* Versions Modal */}
        <Dialog.Root open={versionsOpen} onOpenChange={setVersionsOpen}>
          <Dialog.Portal>
            <Dialog.Overlay className="fixed inset-0 bg-black/40" />
            <Dialog.Content className="fixed left-1/2 top-10 -translate-x-1/2 w-[680px] max-w-[95vw] rounded-lg bg-white shadow-xl border p-4">
              <Dialog.Title className="text-lg font-semibold mb-2">Versions</Dialog.Title>
              <div className="max-h-[60vh] overflow-y-auto">
                {(versions || []).map(v => (
                  <div key={v.id} className="flex items-center justify-between border-b py-2">
                    <div>
                      <div className="text-sm font-medium">{v.id}</div>
                      <div className="text-xs text-gray-600">{v.createdAt}</div>
                    </div>
                    <div className="text-xs text-gray-500">DepthCharts: {v.hasDepthCharts ? 'Yes' : 'No'}</div>
                    <button onClick={()=>restoreVersion(v.id)} className="px-3 py-1.5 bg-blue-600 text-white rounded text-sm">Restore</button>
                  </div>
                ))}
                {(!versions || versions.length===0) && <div className="text-sm text-gray-500">No versions yet.</div>}
              </div>
              <div className="mt-3 text-right"><Dialog.Close className="px-3 py-1.5 border rounded text-sm">Close</Dialog.Close></div>
            </Dialog.Content>
          </Dialog.Portal>
        </Dialog.Root>
      </div>
    </div>
  );
}