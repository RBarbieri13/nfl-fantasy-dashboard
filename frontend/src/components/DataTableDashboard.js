import React, { useMemo, useState, useEffect } from "react";
import Papa from "papaparse";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

// Simple number formatter
const nf = (v) => (v === null || v === undefined || v === "" ? "" : Number(v).toLocaleString());

// Money formatter
const money = (n) => n ? '$' + n.toLocaleString() : '-';

// Value multiplier formatter
const valueX = (fpts, salary) => {
  if (!salary) return '-';
  const x = fpts / (salary/1000);
  const cls = x >= 4 ? 'text-emerald-400 font-semibold' : x >= 3 ? 'text-amber-400 font-semibold' : 'text-red-400 font-semibold';
  return <span className={cls}>{x.toFixed(1)}x</span>;
};

// Position badge component
const PositionBadge = ({ pos }) => {
  const getPositionStyle = (position) => {
    switch(position) {
      case 'RB': return 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30';
      case 'WR': return 'bg-blue-500/15 text-blue-300 border-blue-500/30';
      case 'TE': return 'bg-purple-500/15 text-purple-300 border-purple-500/30';
      case 'QB': return 'bg-red-500/15 text-red-300 border-red-500/30';
      case 'DEF': return 'bg-slate-500/15 text-slate-300 border-slate-500/30';
      default: return 'bg-gray-500/15 text-gray-300 border-gray-500/30';
    }
  };
  
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-bold border ${getPositionStyle(pos)}`}>
      {pos}
    </span>
  );
};

// Column config for display and mapping
const COLUMN_DEFS = [
  { 
    key: "Player", 
    label: "Player", 
    group: "Player",
    width: "min-w-[220px]", 
    align: "left",
    fixed: true,
    render: (r) => (
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-lg bg-slate-700 flex items-center justify-center text-sm font-bold text-slate-200">
          {(r.Player?.match(/[A-Z]/g) || ['#']).slice(0, 2).join('')}
        </div>
        <div>
          <div className="flex items-center gap-2">
            <span className="font-semibold text-slate-100">{r.Player}</span>
            <PositionBadge pos={r.Pos} />
          </div>
          <div className="text-xs text-slate-400">
            {r.TEAM} {r.OPP ? `vs ${r.OPP}` : ''} • Week {r.Week}
          </div>
        </div>
      </div>
    )
  },
  { key: "FPTS", label: "FPTS", group: "Fantasy", align: "center", render: (r) => nf(r.FPTS) },
  { key: "DKSalary", label: "DK $", group: "DFS", align: "center", render: (r) => money(r.DKSalary) },
  { key: "DKProj", label: "DK Proj", group: "DFS", align: "center", render: (r) => nf(r.DKProj) },
  { key: "DKValue", label: "DKx", group: "DFS", align: "center", render: (r) => valueX(r.FPTS, r.DKSalary) },
  { key: "Snaps", label: "Snaps", group: "Usage", align: "center", render: (r) => nf(r.Snaps) },
  { key: "Tgt", label: "TGT", group: "Receiving", align: "center", render: (r) => nf(r.Tgt) },
  { key: "Rec", label: "REC", group: "Receiving", align: "center", render: (r) => nf(r.Rec) },
  { key: "RecYds", label: "YDS", group: "Receiving", align: "center", render: (r) => nf(r.RecYds) },
  { key: "RecTD", label: "TD", group: "Receiving", align: "center", render: (r) => nf(r.RecTD) },
  { key: "RushAtt", label: "ATT", group: "Rushing", align: "center", render: (r) => nf(r.RushAtt) },
  { key: "RushYds", label: "YDS", group: "Rushing", align: "center", render: (r) => nf(r.RushYds) },
  { key: "RushTD", label: "TD", group: "Rushing", align: "center", render: (r) => nf(r.RushTD) },
  { key: "PassAtt", label: "ATT", group: "Passing", align: "center", render: (r) => nf(r.PassAtt) },
  { key: "PassYds", label: "YDS", group: "Passing", align: "center", render: (r) => nf(r.PassYds) },
  { key: "PassTD", label: "TD", group: "Passing", align: "center", render: (r) => nf(r.PassTD) },
];

const GROUP_ORDER = ['Player', 'Fantasy', 'DFS', 'Usage', 'Receiving', 'Rushing', 'Passing'];

// View presets (column visibility)
const VIEWS = {
  'Overview': ['Player', 'FPTS', 'DKSalary', 'DKValue', 'Snaps', 'Tgt', 'Rec', 'RecYds', 'RushAtt', 'RushYds'],
  'Usage': ['Player', 'FPTS', 'Snaps', 'Tgt', 'RushAtt'],
  'DFS': ['Player', 'DKSalary', 'DKProj', 'DKValue', 'FPTS', 'Snaps', 'Tgt', 'RushAtt'],
  'Advanced': ['Player', 'FPTS', 'DKSalary', 'DKProj', 'DKValue', 'Snaps', 'Tgt', 'Rec', 'RecYds', 'RecTD', 'RushAtt', 'RushYds', 'RushTD', 'PassAtt', 'PassYds', 'PassTD'],
};

const LOCAL_KEY = "ff-data-table-v1";
const LOCAL_MODE_KEY = "ff-data-source-mode";

export function DataTableDashboard() {
  const [rawRows, setRawRows] = useState([]);
  const [filters, setFilters] = useState({
    Season: "",
    Week: "",
    Pos: "",
    TEAM: "",
    minFPTS: 0,
    maxFPTS: 100,
    minSnaps: 0,
    maxSnaps: 100,
  });
  const [sort, setSort] = useState({ key: "FPTS", dir: "desc" });
  const [mode, setMode] = useState(() => localStorage.getItem(LOCAL_MODE_KEY) || "upload");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [currentView, setCurrentView] = useState("Overview");
  const [visibleColumns, setVisibleColumns] = useState(new Set(VIEWS.Overview));
  const [selectedRow, setSelectedRow] = useState(null);
  const [searchQuery, setSearchQuery] = useState("");

  // Load from localStorage
  useEffect(() => {
    const saved = localStorage.getItem(LOCAL_KEY);
    if (saved) {
      try {
        const parsed = JSON.parse(saved);
        if (Array.isArray(parsed)) setRawRows(parsed);
      } catch {}
    }
  }, []);

  // Persist mode
  useEffect(() => {
    localStorage.setItem(LOCAL_MODE_KEY, mode);
  }, [mode]);

  // Persist data
  useEffect(() => {
    if (mode === "upload" && rawRows.length) localStorage.setItem(LOCAL_KEY, JSON.stringify(rawRows));
  }, [rawRows, mode]);

  const seasons = useMemo(() => Array.from(new Set(rawRows.map(r => String(r.Season || r.Year || "").trim()))).filter(Boolean), [rawRows]);
  const weeks = useMemo(() => Array.from(new Set(rawRows.map(r => String(r.Week || "").trim()))).filter(Boolean), [rawRows]);
  const positions = useMemo(() => Array.from(new Set(rawRows.map(r => String(r.Pos || "").trim()))).filter(Boolean), [rawRows]);
  const teams = useMemo(() => Array.from(new Set(rawRows.map(r => String(r.TEAM || r.Team || "").trim()))).filter(Boolean), [rawRows]);

  const fptsExtent = useMemo(() => {
    const values = rawRows.map(r => Number(r.FPTS ?? r.Fpts ?? r.FantasyPoints ?? 0)).filter(v => !Number.isNaN(v));
    const min = values.length ? Math.min(...values) : 0;
    const max = values.length ? Math.max(...values) : 100;
    return [Math.floor(min), Math.ceil(max)];
  }, [rawRows]);

  const snapsExtent = useMemo(() => {
    const values = rawRows.map(r => Number(r.Snaps ?? r.SnapCount ?? 0)).filter(v => !Number.isNaN(v));
    const min = values.length ? Math.min(...values) : 0;
    const max = values.length ? Math.max(...values) : 100;
    return [Math.floor(min), Math.ceil(max)];
  }, [rawRows]);

  useEffect(() => {
    // Initialize slider ranges based on data extents
    if (rawRows.length) {
      setFilters(f => ({
        ...f,
        minFPTS: f.minFPTS ?? fptsExtent[0],
        maxFPTS: f.maxFPTS ?? fptsExtent[1],
        minSnaps: f.minSnaps ?? snapsExtent[0],
        maxSnaps: f.maxSnaps ?? snapsExtent[1],
      }));
    }
  }, [rawRows, fptsExtent, snapsExtent]);

  // Default DB filters
  useEffect(() => {
    if (mode === "database" && !filters.Season && !filters.Week) {
      setFilters(f => ({ ...f, Season: "2024", Week: "1" }));
    }
  }, [mode]);

  // DB fetch when in database mode
  useEffect(() => {
    if (mode !== "database") return;
    // Wait until defaults are set
    if (!filters.Season || !filters.Week) return;
    const fetchData = async () => {
      setLoading(true);
      setError("");
      try {
        const params = new URLSearchParams();
        if (filters.Season) params.set("season", filters.Season);
        if (filters.Week) params.set("week", filters.Week);
        if (filters.Pos) params.set("pos", filters.Pos);
        if (filters.TEAM) params.set("team", filters.TEAM);
        // Do NOT send slider constraints on first load to avoid over-filtering
        const url = `${BACKEND_URL}/api/data/aggregate?${params.toString()}`;
        const res = await fetch(url);
        if (!res.ok) throw new Error(`Backend returned ${res.status}`);
        const data = await res.json();
        setRawRows(Array.isArray(data.items) ? data.items : []);
      } catch (e) {
        setError(e.message || "Failed to load from DB");
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [mode, filters.Season, filters.Week, filters.Pos, filters.TEAM]);

  const filtered = useMemo(() => {
    let result = mode === "database" ? rawRows : rawRows.filter(r => {
      const Season = String(r.Season || r.Year || "").trim();
      const Week = String(r.Week || "").trim();
      const Pos = String(r.Pos || "").trim();
      const TEAM = String(r.TEAM || r.Team || "").trim();
      const FPTS = Number(r.FPTS ?? r.Fpts ?? r.FantasyPoints ?? 0);
      const Snaps = Number(r.Snaps ?? r.SnapCount ?? 0);
      if (filters.Season && Season !== filters.Season) return false;
      if (filters.Week && Week !== filters.Week) return false;
      if (filters.Pos && Pos !== filters.Pos) return false;
      if (filters.TEAM && TEAM !== filters.TEAM) return false;
      if (FPTS < (filters.minFPTS ?? -Infinity)) return false;
      if (FPTS > (filters.maxFPTS ?? Infinity)) return false;
      if (Snaps < (filters.minSnaps ?? -Infinity)) return false;
      if (Snaps > (filters.maxSnaps ?? Infinity)) return false;
      return true;
    });

    // Apply search query
    if (searchQuery) {
      result = result.filter(r => 
        r.Player?.toLowerCase().includes(searchQuery.toLowerCase()) ||
        r.TEAM?.toLowerCase().includes(searchQuery.toLowerCase())
      );
    }

    return result;
  }, [rawRows, filters, mode, searchQuery]);

  const sorted = useMemo(() => {
    const k = sort.key;
    const dir = sort.dir === "desc" ? -1 : 1;
    const copy = [...filtered];
    copy.sort((a, b) => {
      const va = Number(a[k] ?? a[k]?.value ?? 0);
      const vb = Number(b[k] ?? b[k]?.value ?? 0);
      if (Number.isNaN(va) || Number.isNaN(vb)) return String(a[k] || "").localeCompare(String(b[k] || "")) * dir;
      return (va - vb) * dir;
    });
    return copy;
  }, [filtered, sort]);

  const handleFiles = (files) => {
    if (!files || !files.length) return;
    const file = files[0];
    const isCSV = file.name.toLowerCase().endsWith(".csv");
    const isJSON = file.name.toLowerCase().endsWith(".json");
    if (isCSV) {
      Papa.parse(file, {
        header: true,
        skipEmptyLines: true,
        complete: (results) => {
          const rows = results.data.map(normalizeRow);
          setRawRows(rows);
        },
      });
    } else if (isJSON) {
      const reader = new FileReader();
      reader.onload = () => {
        try {
          const data = JSON.parse(reader.result);
          const rows = Array.isArray(data) ? data.map(normalizeRow) : (Array.isArray(data.rows) ? data.rows.map(normalizeRow) : []);
          setRawRows(rows);
        } catch (e) {
          alert("Invalid JSON file");
        }
      };
      reader.readAsText(file);
    } else {
      alert("Please upload a CSV or JSON file.");
    }
  };

  function normalizeRow(r) {
    const Season = r.Season ?? r.Year ?? r.season ?? r.year;
    const TEAM = r.TEAM ?? r.Team ?? r.team;
    const OPP = r.OPP ?? r.Opp ?? r.opponent ?? r.opp;
    const FPTS = r.FPTS ?? r.Fpts ?? r.FantasyPoints ?? r.fpts ?? r.fantasy_points;
    const Snaps = r.Snaps ?? r.SnapCount ?? r.snaps;
    const Row = {
      Player: r.Player ?? r.player ?? r.Name ?? r.name,
      Pos: r.Pos ?? r.Position ?? r.position,
      Season,
      Week: r.Week ?? r.week,
      DATE: r.DATE ?? r.Date ?? r.date,
      TEAM,
      OPP,
      FPTS: FPTS !== undefined ? Number(FPTS) : undefined,
      Snaps: Snaps !== undefined ? Number(Snaps) : undefined,
      RushAtt: num(r.RushAtt ?? r.RushingAtt ?? r.RushATT ?? r.Rush_Att ?? r.RushAtts),
      RushYds: num(r.RushYds ?? r.RushingYds ?? r.RushYards),
      RushTD: num(r.RushTD ?? r.RushingTD ?? r.RushTDs),
      Tgt: num(r.Tgt ?? r.Targets ?? r.AttTgt ?? r.Target),
      Rec: num(r.Rec ?? r.Receptions ?? r.Catches),
      RecYds: num(r.RecYds ?? r.ReceivingYds ?? r.ReceivingYards),
      RecTD: num(r.RecTD ?? r.ReceivingTD ?? r.ReceivingTDs),
      PassAtt: num(r.PassAtt ?? r.Att ?? r.PassAttempts ?? r.Attempts),
      PassYds: num(r.PassYds ?? r.PassingYds ?? r.PassingYards),
      PassTD: num(r.PassTD ?? r.PassingTD ?? r.PassingTDs),
      INT: num(r.INT ?? r.Interceptions),
      DKSalary: num(r.DKSalary ?? r.DK_Salary ?? r.SalaryDK ?? r.DKPrice),
      DKProj: num(r.DKProj ?? r.DK_Proj ?? r.ProjectionDK ?? r.DKProjection),
      slate_name: r.slate_name ?? r.Slate ?? r.SlateName,
    };
    return Row;
  }

  function num(v) {
    const n = Number(v);
    return Number.isFinite(n) ? n : undefined;
  }

  const onHeaderClick = (key) => {
    setSort((prev) => {
      if (prev.key === key) {
        return { key, dir: prev.dir === "asc" ? "desc" : "asc" };
      }
      return { key, dir: "desc" };
    });
  };

  const clearData = () => {
    setRawRows([]);
    localStorage.removeItem(LOCAL_KEY);
  };

  const handleViewChange = (view) => {
    setCurrentView(view);
    setVisibleColumns(new Set(VIEWS[view]));
  };

  const visibleColumnDefs = useMemo(() => 
    COLUMN_DEFS.filter(col => visibleColumns.has(col.key)), 
    [visibleColumns]
  );

  // Group columns by their group property
  const columnGroups = useMemo(() => {
    const groups = [];
    GROUP_ORDER.forEach(groupName => {
      const groupCols = visibleColumnDefs.filter(col => col.group === groupName);
      if (groupCols.length > 0) {
        groups.push({ group: groupName, columns: groupCols });
      }
    });
    return groups;
  }, [visibleColumnDefs]);

  return (
    <div className="min-h-screen bg-slate-900 text-slate-100">
      <div className="mx-auto px-4 py-6 max-w-[98vw]">
        {/* Top Bar */}
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-3 px-4 py-3 bg-gradient-to-r from-slate-800 to-slate-700 border border-slate-600 rounded-xl shadow-xl">
              <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-emerald-500 to-blue-500 flex items-center justify-center">
                <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                </svg>
              </div>
              <div>
                <h1 className="text-lg font-bold text-slate-100">Fantasy Flex</h1>
                <div className="text-xs text-slate-400">NFL Player Stats Studio</div>
              </div>
            </div>
            
            {/* Search Bar */}
            <div className="flex items-center gap-3 h-10 bg-slate-800 border border-slate-600 rounded-lg px-3 shadow-lg min-w-[300px]">
              <svg className="w-4 h-4 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <circle cx="11" cy="11" r="7"></circle>
                <path d="M20 20l-3.5-3.5"></path>
              </svg>
              <input 
                type="text"
                placeholder="Search player (press / to focus)…"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="flex-1 bg-transparent outline-none text-slate-100 placeholder-slate-400"
              />
              <div className="text-xs text-slate-500">⌘K</div>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <div className="flex items-center gap-2 bg-slate-800 border border-slate-600 rounded-lg px-3 py-2">
              <span className="text-sm text-slate-300">Source:</span>
              <label className="text-sm flex items-center gap-1 text-slate-200">
                <input 
                  type="radio" 
                  name="source" 
                  value="upload" 
                  checked={mode==="upload"} 
                  onChange={()=>setMode("upload")}
                  className="text-emerald-500" 
                /> Upload
              </label>
              <label className="text-sm flex items-center gap-1 text-slate-200">
                <input 
                  type="radio" 
                  name="source" 
                  value="database" 
                  checked={mode==="database"} 
                  onChange={()=>setMode("database")}
                  className="text-emerald-500" 
                /> Database
              </label>
            </div>
            
            {mode === "upload" && (
              <>
                <label className="px-4 py-2 bg-gradient-to-r from-emerald-600 to-emerald-500 text-white text-sm rounded-lg hover:from-emerald-700 hover:to-emerald-600 cursor-pointer shadow-lg transition-all">
                  <svg className="w-4 h-4 inline mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 3v12m0 0l-4-4m4 4l4-4M5 19h14" />
                  </svg>
                  Upload CSV/JSON
                  <input type="file" className="hidden" accept=".csv,.json" onChange={(e) => handleFiles(e.target.files)} />
                </label>
                <button 
                  onClick={clearData} 
                  className="px-4 py-2 bg-slate-700 text-slate-200 text-sm rounded-lg hover:bg-slate-600 border border-slate-600 transition-all"
                >
                  Clear
                </button>
              </>
            )}
          </div>
        </div>

        {/* Filters */}
        <div className="grid grid-cols-2 md:grid-cols-6 gap-2 bg-white p-3 rounded-md border mb-3">
          <select value={filters.Season} onChange={(e)=>setFilters(f=>({...f, Season: e.target.value}))} className="border rounded px-2 py-1">
            <option value="">Season</option>
            {seasons.map(s => <option key={s} value={s}>{s}</option>)}
          </select>
          <select value={filters.Week} onChange={(e)=>setFilters(f=>({...f, Week: e.target.value}))} className="border rounded px-2 py-1">
            <option value="">Week</option>
            {weeks.map(w => <option key={w} value={w}>{w}</option>)}
          </select>
          <select value={filters.Pos} onChange={(e)=>setFilters(f=>({...f, Pos: e.target.value}))} className="border rounded px-2 py-1">
            <option value="">Position</option>
            {positions.map(p => <option key={p} value={p}>{p}</option>)}
          </select>
          <select value={filters.TEAM} onChange={(e)=>setFilters(f=>({...f, TEAM: e.target.value}))} className="border rounded px-2 py-1">
            <option value="">Team</option>
            {teams.map(t => <option key={t} value={t}>{t}</option>)}
          </select>

          {/* FPTS slider */}
          <div className="col-span-2 md:col-span-1 flex flex-col">
            <label className="text-xs text-gray-600">FPTS {filters.minFPTS} - {filters.maxFPTS}</label>
            <div className="flex gap-1 items-center">
              <input type="range" min={fptsExtent[0]} max={fptsExtent[1]} value={filters.minFPTS} onChange={(e)=>setFilters(f=>({...f, minFPTS: Number(e.target.value)}))} className="w-full" />
              <input type="range" min={fptsExtent[0]} max={fptsExtent[1]} value={filters.maxFPTS} onChange={(e)=>setFilters(f=>({...f, maxFPTS: Number(e.target.value)}))} className="w-full" />
            </div>
          </div>

          {/* Snaps slider */}
          <div className="col-span-2 md:col-span-1 flex flex-col">
            <label className="text-xs text-gray-600">Snaps {filters.minSnaps} - {filters.maxSnaps}</label>
            <div className="flex gap-1 items-center">
              <input type="range" min={snapsExtent[0]} max={snapsExtent[1]} value={filters.minSnaps} onChange={(e)=>setFilters(f=>({...f, minSnaps: Number(e.target.value)}))} className="w-full" />
              <input type="range" min={snapsExtent[0]} max={snapsExtent[1]} value={filters.maxSnaps} onChange={(e)=>setFilters(f=>({...f, maxSnaps: Number(e.target.value)}))} className="w-full" />
            </div>
          </div>
          {mode === "database" && (
            <div className="col-span-2 md:col-span-1 flex items-center text-sm text-gray-600">{loading ? "Loading from DB..." : error ? <span className="text-red-600">{error}</span> : "DB Loaded"}</div>
          )}
        </div>

        {/* Table */}
        <div className="overflow-auto rounded-md bg-white">
          <table className="min-w-full text-sm border-separate" style={{ borderSpacing: 0 }}>
            <thead className="sticky top-0 bg-white z-10">
              <tr>
                {COLUMN_DEFS.map(col => (
                  <th
                    key={col.key}
                    onClick={() => onHeaderClick(col.key)}
                    className={`px-3 py-2 whitespace-nowrap cursor-pointer font-semibold text-gray-700 ${col.width || ""}`}
                    style={{
                      position: 'sticky',
                      top: 0,
                      background: 'white',
                      borderBottom: '1px solid #E5E7EB',
                      textAlign: col.align || 'left'
                    }}
                  >
                    <div className="flex items-center gap-1">
                      <span>{col.label}</span>
                      {sort.key === col.key && (
                        <span className="text-xs text-gray-400">{sort.dir === "asc" ? "▲" : "▼"}</span>
                      )}
                    </div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {sorted.length === 0 ? (
                <tr>
                  <td className="px-2 py-6 text-center text-gray-500" colSpan={COLUMN_DEFS.length}>
                    {mode === "database" ? "No data from DB for these filters yet" : "Upload a CSV/JSON export to view data"}
                  </td>
                </tr>
              ) : (
                sorted.map((r, i) => (
                  <tr key={i}>
                    {COLUMN_DEFS.map(c => (
                      <td
                        key={c.key}
                        className={`px-3 py-2 whitespace-nowrap ${c.width || ""}`}
                        style={{
                          borderBottom: '1px solid #E5E7EB',
                          borderRight: '1px solid #F1F5F9',
                          textAlign: c.align || 'left',
                          color: '#111827',
                          background: i % 2 === 0 ? '#FFFFFF' : '#F9FAFB'
                        }}
                      >
                        {typeof r[c.key] === "number" ? nf(r[c.key]) : (r[c.key] ?? "")}
                      </td>
                    ))}
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}