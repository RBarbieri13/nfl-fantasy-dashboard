import React, { useMemo, useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import * as Tabs from "@radix-ui/react-tabs";
import * as Dialog from "@radix-ui/react-dialog";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

// --- Simple parser that converts the pasted block into sections ---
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
    lineup: {
      QB: 1,
      WR: 2,
      RB: 2,
      TE: 1,
      WRT: 2,
      SUPER_FLEX: 1,
      DEF: 1,
      BENCH: 7,
    },
  };

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (!line) continue;

    if (/^\[H2\]\s*/i.test(line)) {
      // New section
      const title = line.replace(/^\[H2\]\s*/i, "").trim();
      currentH2 = { title, subsections: [], items: [] };
      sections.push(currentH2);
      currentH3 = null;
      continue;
    }

    if (/^\[H3\]\s*/i.test(line)) {
      const title = line.replace(/^\[H3\]\s*/i, "").trim();
      currentH3 = { title, items: [] };
      currentH2 = currentH2 || { title: "Untitled", subsections: [], items: [] };
      currentH2.subsections.push(currentH3);
      continue;
    }

    // bullets or plain text
    if (currentH3) {
      pushPara(currentH3, line.replace(/^\[NOTE\]|\[\/NOTE\]/gi, "").trim());
    } else if (currentH2) {
      pushPara(currentH2, line.replace(/^\[NOTE\]|\[\/NOTE\]/gi, "").trim());
    }
  }

  // Attempt to extract remaining picks
  const remainingPicks = [];
  lines.forEach((l) => {
    const m = l.match(/^R(\d+)\s*[\u2192\-\>]+\s*\((\d+)\)/i);
    if (m) remainingPicks.push({ round: Number(m[1]), overall: Number(m[2]) });
  });

  // Attempt to extract keepers by teams
  const keepers = [];
  let currentTeam = null;
  lines.forEach((l) => {
    if (/Team Keepers/i.test(l)) return; // header
    if (/^[A-Z].+Team$|—\s*R\d+/.test(l)) {
      // team line or keeper line
      const teamMatch = l.match(/^(.+Team|.+Rocket|Don’t beat me I’m disabled|Don't beat me I'm disabled|PHILLYPHILLY|The Silver Bullets|C be on C Ma Pu|Cha Cha Wambo.*|Danes Dazzling Dores|Ryan’s Team|Rory’s Red Rocket|Andrew’s Amazing Team|Rock Goronsky’s Team|Dongrey Blonga|LadyA)$/i);
      if (teamMatch) {
        currentTeam = teamMatch[1];
        return;
      }
      const km = l.match(/R(\d+)\s*\((\d+)\)\s*([^\(]+)\(([^•\)]+)\s*•\s*([A-Z]{2,})\)/i);
      if (km && currentTeam) {
        keepers.push({
          team: currentTeam,
          round: Number(km[1]),
          overall: Number(km[2]),
          player: km[3].trim(),
          nflTeam: km[4].trim(),
          pos: km[5].trim(),
        });
      }
    }
  });

  return { sections, meta: { remainingPicks, keepers, leagueConfig } };
}

export function DraftPrepDashboard() {
  const qc = useQueryClient();
  const [importOpen, setImportOpen] = useState(false);
  const [rawInput, setRawInput] = useState("");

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
      const res = await fetch(`${BACKEND_URL}/api/draftprep`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) throw new Error("Failed to save draft prep");
      return res.json();
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ["draftprep"] }),
  });

  const content = data?.content || { sections: [], meta: {} };
  const sections = content.sections || [];
  const meta = content.meta || {};

  const tabs = useMemo(
    () => [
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
    ],
    []
  );

  const handleImport = () => {
    const parsed = parseDraftContent(rawInput);
    saveMutation.mutate({
      raw: rawInput,
      content: parsed,
      leagueConfig: parsed.meta.leagueConfig,
    });
    setImportOpen(false);
    setRawInput("");
  };

  const leagueLine = (k, v) => (
    <div className="flex justify-between text-sm py-0.5"><span className="text-gray-600">{k}</span><span className="font-mono">{String(v)}</span></div>
  );

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="mx-auto px-3 py-3 max-w-[98vw]">
        <div className="flex items-center justify-between mb-3">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Draft Prep</h1>
            <p className="text-sm text-gray-600">League-aware, draft‑day toolkit with your pasted content</p>
          </div>
          <Dialog.Root open={importOpen} onOpenChange={setImportOpen}>
            <Dialog.Trigger className="px-3 py-1.5 bg-blue-600 text-white rounded-md text-sm hover:bg-blue-700">Paste / Import</Dialog.Trigger>
            <Dialog.Portal>
              <Dialog.Overlay className="fixed inset-0 bg-black/40" />
              <Dialog.Content className="fixed left-1/2 top-10 -translate-x-1/2 w-[960px] max-w-[95vw] rounded-lg bg-white shadow-xl border p-4">
                <Dialog.Title className="text-lg font-semibold mb-2">Paste your content block</Dialog.Title>
                <p className="text-sm text-gray-600 mb-3">We’ll parse [H2]/[H3] headings and bullets into structured tabs. You can re‑import anytime; versions are saved.</p>
                <textarea value={rawInput} onChange={(e)=>setRawInput(e.target.value)} className="w-full h-72 border rounded p-2 font-mono text-[12px]" placeholder="Paste your Draft Playbook here..." />
                <div className="mt-3 flex justify-end gap-2">
                  <Dialog.Close className="px-3 py-1.5 rounded border">Cancel</Dialog.Close>
                  <button onClick={handleImport} className="px-3 py-1.5 bg-green-600 text-white rounded hover:bg-green-700" disabled={saveMutation.isPending}>Import & Save</button>
                </div>
              </Dialog.Content>
            </Dialog.Portal>
          </Dialog.Root>
        </div>

        {isLoading ? (
          <div className="text-sm text-gray-600">Loading…</div>
        ) : error ? (
          <div className="text-sm text-red-600">{String(error)}</div>
        ) : (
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
                  </div>
                  <div className="rounded border p-3">
                    <div className="text-xs uppercase text-gray-500 mb-2">Starters</div>
                    {Object.entries(meta.leagueConfig?.lineup || {}).map(([k,v]) => leagueLine(k, v))}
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
                        <th className="py-1">Team</th>
                        <th className="py-1">Round</th>
                        <th className="py-1">Overall</th>
                        <th className="py-1">Player</th>
                        <th className="py-1">NFL</th>
                        <th className="py-1">Pos</th>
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

              {/* Values & other tabs – render H2/H3 content */}
              {tabs.slice(2, 11).map((t) => (
                <section id={t.key} key={t.key} className="mb-6 bg-white rounded-md border">
                  <div className="px-3 py-2 border-b font-semibold">{t.label}</div>
                  <div className="p-3 grid md:grid-cols-2 gap-3">
                    {sections
                      .filter((s) => s.title.toLowerCase().includes(t.label.split(" ")[0].toLowerCase()))
                      .map((s, si) => (
                        <div key={si} className="rounded border p-3">
                          <div className="font-semibold mb-1">{s.title}</div>
                          {s.items?.length ? (
                            <ul className="list-disc ml-5 text-sm text-gray-800 space-y-1">
                              {s.items.map((it, i) => (
                                <li key={i}>{it}</li>
                              ))}
                            </ul>
                          ) : null}
                          {s.subsections?.map((ss, j) => (
                            <div key={j} className="mt-2">
                              <div className="text-xs uppercase text-gray-500 mb-1">{ss.title}</div>
                              <ul className="list-disc ml-5 text-sm text-gray-800 space-y-1">
                                {(ss.items || []).map((it, k) => (<li key={k}>{it}</li>))}
                              </ul>
                            </div>
                          ))}
                        </div>
                      ))}
                    {!sections.length && <div className="text-sm text-gray-500">Paste content to populate</div>}
                  </div>
                </section>
              ))}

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
        )}
      </div>
    </div>
  );
}