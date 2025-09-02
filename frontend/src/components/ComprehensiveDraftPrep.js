import React, { useState, useMemo, useEffect } from "react";
import { useQuery } from "@tanstack/react-query";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

// Comprehensive Draft Prep Dashboard with all detailed content
export function ComprehensiveDraftPrep() {
  const [activeTab, setActiveTab] = useState("league-hub");

  // Fetch all draft data
  const [league, setLeague] = useState(() => localStorage.getItem('league_key') || 'LOONGI');

  const { data: leagues } = useQuery({
    queryKey: ['leagues'],
    queryFn: async () => {
      const r = await fetch(`${BACKEND_URL}/api/draftprep/leagues`);
      if (!r.ok) throw new Error('Failed to load leagues');
      return r.json();
    }
  });

  const { data: allData, isLoading } = useQuery({
    queryKey: ["draftprep-all", league],
    queryFn: async () => {
      const res = await fetch(`${BACKEND_URL}/api/draftprep/all-data?league=${encodeURIComponent(league)}`);
      if (!res.ok) throw new Error("Failed to fetch draft data");
      return res.json();
    },
  });

  useEffect(() => { localStorage.setItem('league_key', league); }, [league]);

  const tabs = [
    { key: "league-hub", label: "League Hub", icon: "🏈" },
    { key: "draft-board", label: "Draft Board", icon: "📋" },
    { key: "pick-plan", label: "My Team: Pick Plan", icon: "🎯" },
    { key: "expert-picks", label: "Expert Picks", icon: "⭐" },
    { key: "position-strategy", label: "Position Strategy", icon: "📚" },
    { key: "values-sleepers", label: "Values & Sleepers", icon: "💎" },
    { key: "adp-gaps", label: "ADP Risers/Fallers", icon: "📈" },
    { key: "macro-strategy", label: "Macro Strategy", icon: "🧠" },
    { key: "avoid", label: "Players to Avoid", icon: "⚠️" },
    { key: "opponents", label: "Opponent Tendencies", icon: "👥" },
    { key: "stacks", label: "Stacks & Correlation", icon: "🔗" },
    { key: "depth-charts", label: "Depth Charts", icon: "📊" },
    { key: "platform-gaps", label: "Platform ADP Gaps", icon: "💰" },
    { key: "fantasypros", label: "FantasyPros Rankings", icon: "🧮" },
    { key: "risk-matrix", label: "Risk Matrix", icon: "🚨" },
    { key: "draft-day", label: "Draft Day Mode", icon: "⚡" }
  ];

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading comprehensive draft data...</p>
        </div>
      </div>
    );
  }

  const renderTabContent = () => {
    if (!allData) return <div>No data available</div>;

    switch (activeTab) {
      case "league-hub":
        return <LeagueHub data={allData} />;
      case "draft-board":
        return <DraftBoard data={allData} />;
      case "pick-plan":
        return <PickPlan data={allData} />;
      case "expert-picks":
        return <ExpertPicks data={allData} />;
      case "position-strategy":
        return <PositionStrategy data={allData} />;
      case "values-sleepers":
        return <ValuesSleepers data={allData} />;
      case "adp-gaps":
        return <ADPGaps data={allData} />;
      case "avoid":
        return <PlayersToAvoid data={allData} />;
      case "opponents":
        return <OpponentTendencies data={allData} />;
      case "stacks":
        return <StacksCorrelation data={allData} />;
      case "depth-charts":
        return <DepthCharts data={allData} />;
      case "platform-gaps":
        return <PlatformGaps data={allData} />;
      case "fantasypros":
        return <FantasyProsRankings />;
      case "risk-matrix":
        return <RiskMatrix data={allData} />;
      case "macro-strategy":
        return <MacroStrategy league={allData?.league_key} />;
      case "draft-day":
        return <DraftDayMode data={allData} />;
      default:
        return <div>Select a tab</div>;
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                Fantasy Football Command Center
              </h1>
              <div className="flex items-center gap-2 mt-1">
                <label className="text-sm text-gray-600">League:</label>
                <select value={league} onChange={(e)=>setLeague(e.target.value)} className="border rounded px-2 py-1 text-sm">
                  {(leagues?.leagues || ['LOONGI','LOEG']).map((lk)=> (
                    <option key={lk} value={lk}>{lk}</option>
                  ))}
                </select>
              </div>
            </div>
            <div className="text-right">
              <div className="text-sm text-gray-500">Draft Status</div>
              <div className="text-lg font-semibold text-green-600">Ready</div>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 py-6">
        <div className="flex gap-6">
          {/* Left Sidebar - Tab Navigation */}
          <div className="w-64 flex-none">
            <div className="bg-white rounded-lg shadow-sm border sticky top-6">
              <div className="p-4 border-b">
                <h3 className="font-semibold text-gray-900">Draft Prep Tabs</h3>
              </div>
              <nav className="p-2">
                {tabs.map((tab) => (
                  <button
                    key={tab.key}
                    onClick={() => setActiveTab(tab.key)}
                    className={`w-full text-left px-3 py-2.5 rounded-md mb-1 transition-colors ${
                      activeTab === tab.key
                        ? "bg-blue-100 text-blue-700 font-medium"
                        : "text-gray-700 hover:bg-gray-100"
                    }`}
                  >
                    <span className="mr-2">{tab.icon}</span>
                    {tab.label}
                  </button>
                ))}
              </nav>
            </div>
          </div>

          {/* Main Content Area */}
          <div className="flex-1">
            <div className="bg-white rounded-lg shadow-sm border min-h-96">
              {renderTabContent()}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

// League Hub Component
function LeagueHub({ data }) {
  const settings = data.league_settings || {};
  const keepers = data.keepers || { your_keepers: [], league_keepers: [] };
  const draftOrder = data.draft_order;
  
  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">League Hub</h2>
      
      {/* League Settings */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        <div className="bg-gradient-to-r from-blue-50 to-blue-100 rounded-lg p-4">
          <h3 className="font-semibold text-blue-900 mb-3">League Format</h3>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span>Format:</span>
              <span className="font-semibold">{settings.format}</span>
            </div>
            <div className="flex justify-between">
              <span>Draft Position:</span>
              <span className="font-semibold">{settings.draft_position ? `#${settings.draft_position}` : '—'}</span>
            </div>
            <div className="flex justify-between">
              <span>Scoring:</span>
              <span className="font-semibold">{settings.scoring}</span>
            </div>
          </div>
        </div>

        <div className="bg-gradient-to-r from-green-50 to-green-100 rounded-lg p-4">
          <h3 className="font-semibold text-green-900 mb-3">Your Keepers</h3>
          <div className="space-y-2">
            {(keepers.your_keepers || []).map((keeper, idx) => (
              <div key={idx} className="text-sm">
                <div className="font-semibold">{keeper.player}</div>
                <div className="text-green-700">
                  R{keeper.round} ({keeper.nfl_team} {keeper.position}) - 
                  +{keeper.value_generated} picks value
                </div>
              </div>
            ))}
            {(!keepers.your_keepers || keepers.your_keepers.length === 0) && (
              <div className="text-sm text-gray-600">No personal keepers set</div>
            )}
          </div>
        </div>

        <div className="bg-gradient-to-r from-purple-50 to-purple-100 rounded-lg p-4">
          <h3 className="font-semibold text-purple-900 mb-3">Lineup Requirements</h3>
          <div className="grid grid-cols-2 gap-2 text-sm">
            {Object.entries(settings.lineup || {}).map(([pos, count]) => (
              <div key={pos} className="flex justify-between">
                <span>{pos}:</span>
                <span className="font-semibold">{count}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Your Remaining Picks */}
      <div className="mb-8">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Your Remaining Picks</h3>
        <div className="bg-gray-50 rounded-lg p-4">
          <div className="flex flex-wrap gap-2">
            {(data.remaining_picks || []).map((pick, idx) => (
              <div key={idx} className="bg-white px-3 py-1 rounded-md border text-sm font-semibold">
                #{pick}
              </div>
            ))}
            {(!data.remaining_picks || data.remaining_picks.length === 0) && (
              <div className="text-sm text-gray-600">No remaining picks provided</div>
            )}
          </div>
        </div>
      </div>

      {/* Draft Order (for LOEG) */}
      {draftOrder && (
        <div className="mb-8">
          <h3 className="text-lg font-semibold text-gray-900 mb-2">2025 Draft Order</h3>
          <div className="space-y-3">
            {(draftOrder.rounds || []).map((r) => (
              <div key={r.round} className="border rounded">
                <div className="px-3 py-1 border-b font-medium">Round {r.round}</div>
                <div className="p-2 overflow-x-auto">
                  <table className="min-w-[600px] w-full text-sm">
                    <thead>
                      <tr className="text-left text-gray-600 border-b">
                        <th className="py-1 px-2">Pick</th>
                        <th className="py-1 px-2">Team</th>
                        <th className="py-1 px-2">Keeper</th>
                      </tr>
                    </thead>
                    <tbody>
                      {(r.picks || []).map((p) => (
                        <tr key={p.pick} className="border-b last:border-b-0">
                          <td className="py-1 px-2">{p.pick}</td>
                          <td className="py-1 px-2">{p.team}</td>
                          <td className="py-1 px-2 text-gray-700">
                            {p.keeper ? `${p.keeper.player} (${p.keeper.nfl_team} - ${p.keeper.pos})` : '—'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* All League Keepers */}
      <div>
        <h3 className="text-lg font-semibold text-gray-900 mb-4">League Keeper Analysis</h3>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {(keepers.league_keepers || []).map((team, idx) => (
            <div key={idx} className="border rounded-lg p-4">
              <h4 className="font-semibold text-gray-900 mb-2">{team.team}</h4>
              <div className="space-y-1">
                {team.keepers.map((keeper, kidx) => (
                  <div key={kidx} className="text-sm text-gray-600">
                    R{keeper.round} ({keeper.overall}) - {keeper.player} ({keeper.nfl_team} {keeper.position})
                  </div>
                ))}
              </div>
            </div>
          ))}
          {(!keepers.league_keepers || keepers.league_keepers.length === 0) && (
            <div className="text-sm text-gray-600">No league keepers provided</div>
          )}
        </div>
      </div>
    </div>
  );
}

// Draft Board Component  
function DraftBoard({ data }) {
  const keepers = data.keepers.league_keepers;
  
  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">Draft Board</h2>
      
      <div className="mb-6">
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <h3 className="font-semibold text-blue-900 mb-2">Draft Board Overview</h3>
          <p className="text-sm text-blue-800">
            Track all keeper values and remaining draft capital for each team. 
            Use this to predict opponent behavior and identify value opportunities.
          </p>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full border-collapse border border-gray-300">
          <thead>
            <tr className="bg-gray-50">
              <th className="border border-gray-300 px-4 py-3 text-left font-semibold">Team</th>
              <th className="border border-gray-300 px-4 py-3 text-left font-semibold">Keeper 1</th>
              <th className="border border-gray-300 px-4 py-3 text-left font-semibold">Keeper 2</th>
              <th className="border border-gray-300 px-4 py-3 text-left font-semibold">Primary Need</th>
              <th className="border border-gray-300 px-4 py-3 text-left font-semibold">Strategy</th>
            </tr>
          </thead>
          <tbody>
            {keepers.map((team, idx) => (
              <tr key={idx} className={idx % 2 === 0 ? "bg-white" : "bg-gray-50"}>
                <td className="border border-gray-300 px-4 py-3 font-semibold">
                  {team.team}
                </td>
                <td className="border border-gray-300 px-4 py-3">
                  <div className="text-sm">
                    <div className="font-medium">{team.keepers[0]?.player || "None"}</div>
                    {team.keepers[0] && (
                      <div className="text-gray-600">
                        R{team.keepers[0].round} ({team.keepers[0].nfl_team} {team.keepers[0].position})
                      </div>
                    )}
                  </div>
                </td>
                <td className="border border-gray-300 px-4 py-3">
                  <div className="text-sm">
                    <div className="font-medium">{team.keepers[1]?.player || "None"}</div>
                    {team.keepers[1] && (
                      <div className="text-gray-600">
                        R{team.keepers[1].round} ({team.keepers[1].nfl_team} {team.keepers[1].position})
                      </div>
                    )}
                  </div>
                </td>
                <td className="border border-gray-300 px-4 py-3 text-sm">
                  {getTeamNeed(team)}
                </td>
                <td className="border border-gray-300 px-4 py-3 text-sm">
                  {getTeamStrategy(team)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// Helper functions for draft board analysis
function getTeamNeed(team) {
  const positions = team.keepers.map(k => k.position);
  if (!positions.includes("QB")) return "QB (Critical)";
  if (!positions.includes("RB")) return "RB (High)";
  if (!positions.includes("WR")) return "WR (High)";
  return "Depth/BPA";
}

function getTeamStrategy(team) {
  const positions = team.keepers.map(k => k.position);
  if (positions.includes("QB") && positions.includes("RB")) return "WR focused build";
  if (positions.includes("QB")) return "RB early, then WR";
  return "QB desperation likely";
}

// Pick Plan Component
function PickPlan({ data }) {
  const strategy = data.strategy;
  const picks = data.remaining_picks;
  
  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">My Team: Pick Plan</h2>
      
      <div className="mb-6">
        <div className="bg-green-50 border border-green-200 rounded-lg p-4">
          <h3 className="font-semibold text-green-900 mb-2">Draft Strategy Overview</h3>
          <p className="text-sm text-green-800">
            With Daniels and Nacua as keepers, you have massive positional advantages. 
            Focus on RB early, then build depth and exploit value.
          </p>
        </div>
      </div>

      <div className="space-y-6">
        {Object.entries(strategy).map(([round, info]) => (
          <div key={round} className="border rounded-lg p-4">
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-lg font-semibold text-gray-900 capitalize">
                {round.replace('_', ' ')} - Pick #{info.pick}
              </h3>
              {info.status && (
                <span className="bg-blue-100 text-blue-800 px-2 py-1 rounded-md text-sm font-semibold">
                  {info.status}
                </span>
              )}
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <h4 className="font-semibold text-gray-700 mb-2">Strategy</h4>
                <p className="text-sm text-gray-600 mb-2">{info.primary_strategy || info.strategy}</p>
                {info.rationale && (
                  <p className="text-xs text-gray-500">{info.rationale}</p>
                )}
              </div>
              
              <div>
                <h4 className="font-semibold text-gray-700 mb-2">Targets</h4>
                <div className="space-y-1">
                  {(info.primary_targets || info.targets || []).map((target, idx) => (
                    <div key={idx} className="text-sm bg-gray-50 px-2 py-1 rounded">
                      {target}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

// Values & Sleepers Component
function ValuesSleepers({ data }) {
  const values = data.values_sleepers;
  
  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">Values & Sleepers</h2>
      
      {/* Tier 1 - Foundational Values */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 mb-4 flex items-center">
          <span className="w-4 h-4 bg-purple-500 rounded-full mr-2"></span>
          Tier 1: Foundational Value (Rounds 3-6)
        </h3>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {values.tier_1_foundational.map((player, idx) => (
            <div key={idx} className="border border-purple-200 rounded-lg p-4 bg-purple-50">
              <div className="flex items-center justify-between mb-2">
                <h4 className="font-semibold text-purple-900">
                  {player.player} ({player.nfl_team} {player.position})
                </h4>
                <div className="text-right">
                  <div className="text-sm text-purple-700">VOA: +{player.voa_score}</div>
                  <div className="text-xs text-purple-600">ADP: {player.adp_rank}</div>
                </div>
              </div>
              <p className="text-sm text-purple-800 mb-2">{player.rationale}</p>
              <div className="text-xs text-purple-600">Source: {player.source}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Tier 2 - Calculated Gambles */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 mb-4 flex items-center">
          <span className="w-4 h-4 bg-blue-500 rounded-full mr-2"></span>
          Tier 2: Calculated Gambles (Rounds 7+)
        </h3>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {values.tier_2_calculated_gambles.map((player, idx) => (
            <div key={idx} className="border border-blue-200 rounded-lg p-4 bg-blue-50">
              <div className="flex items-center justify-between mb-2">
                <h4 className="font-semibold text-blue-900">
                  {player.player} ({player.nfl_team} {player.position})
                </h4>
                <div className="text-right">
                  <div className="text-sm text-blue-700">VOA: +{player.voa_score}</div>
                  <div className="text-xs text-blue-600">ADP: {player.adp_rank}</div>
                </div>
              </div>
              <p className="text-sm text-blue-800 mb-2">{player.rationale}</p>
              <div className="text-xs text-blue-600">Source: {player.source}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Tier 3 - Elite Handcuffs */}
      <div>
        <h3 className="text-xl font-semibold text-gray-900 mb-4 flex items-center">
          <span className="w-4 h-4 bg-green-500 rounded-full mr-2"></span>
          Tier 3: Elite Insurance Policies (Late Rounds)
        </h3>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {values.tier_3_elite_handcuffs.map((player, idx) => (
            <div key={idx} className="border border-green-200 rounded-lg p-4 bg-green-50">
              <div className="flex items-center justify-between mb-2">
                <h4 className="font-semibold text-green-900">
                  {player.player} ({player.nfl_team} {player.position})
                </h4>
                <div className="text-right">
                  <div className="text-sm text-green-700">VOA: +{player.voa_score}</div>
                  <div className="text-xs text-green-600">ADP: {player.adp_rank}</div>
                </div>
              </div>
              <p className="text-sm text-green-800 mb-2">{player.rationale}</p>
              <div className="text-xs text-green-600">Source: {player.source}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

// ADP Gaps Component (Placeholder - would continue implementing all components)
function ADPGaps({ data }) {
  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">ADP Risers/Fallers</h2>
      <div className="text-center py-12 text-gray-500">
        Market movement analysis and expert vs consensus gaps coming soon...
      </div>
    </div>
  );
}

// Expert Picks - Dense list + search + ADP/Risk chips
function ExpertPicks({ data }) {
  const expert = data.expert_picks;
  const gaps = data.platform_gaps;
  const risk = data.risk_assessment;

  const [view, setView] = useState(() => localStorage.getItem("xp_view") || "erickson");
  const [position, setPosition] = useState(() => localStorage.getItem("xp_pos") || "ALL");
  const [query, setQuery] = useState(() => localStorage.getItem("xp_q") || "");

  useEffect(() => { localStorage.setItem("xp_view", view); }, [view]);
  useEffect(() => { localStorage.setItem("xp_pos", position); }, [position]);
  useEffect(() => { localStorage.setItem("xp_q", query); }, [query]);

  const ericksonData = useMemo(() => {
    const out = [];
    const mapPos = {
      quarterbacks: "QB",
      running_backs: "RB",
      wide_receivers: "WR",
      tight_ends: "TE",
    };
    Object.entries(expert.erickson_must_haves).forEach(([k, arr]) => {
      if (!Array.isArray(arr)) return;
      const pos = mapPos[k] || "";
      arr.forEach((p) => out.push({ ...p, pos }));
    });
    return out;
  }, [expert]);

  const fitzSleepers = useMemo(() => {
    const res = [];
    Object.entries(expert.fitz_analysis.sleepers).forEach(([pos, list]) => {
      list.forEach((name) => res.push({ player: name, pos }));
    });
    return res;
  }, [expert]);

  const fitzBusts = useMemo(() => {
    const res = [];
    Object.entries(expert.fitz_analysis.busts).forEach(([pos, list]) => {
      list.forEach((name) => res.push({ player: name, pos }));
    });
    return res;
  }, [expert]);

  function findAdpChip(player) {
    const sources = [
      ...(gaps.espn_values || []).map((x) => ({ ...x, src: "ESPN", gap: x.gap })),
      ...(gaps.yahoo_values || []).map((x) => ({ ...x, src: "Yahoo", gap: x.gap })),
      ...(gaps.sleeper_values || []).map((x) => ({ ...x, src: "Sleeper", gap: x.gap })),
    ];
    const match = sources.find((s) => (s.player || "").toLowerCase() === player.toLowerCase());
    if (!match || match.gap === undefined) return null;
    const sign = match.gap > 0 ? "+" : "";
    return { text: `Δ ${sign}${match.gap} ${match.src}`, positive: match.gap > 0 };
  }

  function findRiskChip(player) {
    const hi = (risk.high_risk_avoid || []).find((r) => r.player.toLowerCase() === player.toLowerCase());
    if (hi) return { text: hi.risk_level || "High", level: "high" };
    const mid = (risk.medium_risk || []).find((r) => r.player.toLowerCase() === player.toLowerCase());
    if (mid) return { text: mid.risk_level || "Medium", level: "medium" };
    return null;
  }

  const rows = useMemo(() => {
    let base = [];
    if (view === "erickson") base = ericksonData;
    else if (view === "sleepers") base = fitzSleepers;
    else if (view === "busts") base = fitzBusts;
    else if (view === "consensus_targets") base = (expert.expert_consensus.agreed_targets || []).map((x) => ({ ...x, pos: "" }));
    else if (view === "consensus_fades") base = (expert.expert_consensus.agreed_fades || []).map((x) => ({ ...x, pos: "" }));

    const filtered = base.filter((r) => {
      const passPos = position === "ALL" || (r.pos || "").toUpperCase() === position.toUpperCase();
      const q = query.trim().toLowerCase();
      const passQ = !q || (r.player || "").toLowerCase().includes(q) || (r.rationale || "").toLowerCase().includes(q) || (r.upside || "").toLowerCase().includes(q);
      return passPos && passQ;
    });
    return filtered;
  }, [view, position, query, ericksonData, fitzSleepers, fitzBusts, expert]);

  return (
    <div className="p-4">
      <div className="flex flex-wrap items-center gap-2 mb-3">
        <select className="border rounded px-2 py-1 text-sm" value={view} onChange={(e) => setView(e.target.value)}>
          <option value="erickson">Erickson Must Haves</option>
          <option value="sleepers">Fitz Sleepers</option>
          <option value="busts">Fitz Busts</option>
          <option value="consensus_targets">Consensus Targets</option>
          <option value="consensus_fades">Consensus Fades</option>
        </select>
        <select className="border rounded px-2 py-1 text-sm" value={position} onChange={(e) => setPosition(e.target.value)}>
          <option value="ALL">All</option>
          <option value="QB">QB</option>
          <option value="RB">RB</option>
          <option value="WR">WR</option>
          <option value="TE">TE</option>
        </select>
        <input className="border rounded px-2 py-1 text-sm w-64" placeholder="Search players, rationale..." value={query} onChange={(e) => setQuery(e.target.value)} />
      </div>

      <div className="overflow-x-auto">
        <table className="min-w-[960px] w-full text-sm">
          <thead>
            <tr className="text-left text-gray-600 border-b">
              <th className="py-1 px-2">Player</th>
              <th className="py-1 px-2">Pos</th>
              <th className="py-1 px-2">Team</th>
              <th className="py-1 px-2">Target</th>
              <th className="py-1 px-2">Upside</th>
              <th className="py-1 px-2">Rationale</th>
              <th className="py-1 px-2">Chips</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r, idx) => {
              const adp = r.player ? findAdpChip(r.player) : null;
              const riskChip = r.player ? findRiskChip(r.player) : null;
              return (
                <tr key={idx} className="border-b last:border-b-0 align-top">
                  <td className="py-1 px-2 font-medium">{r.player}</td>
                  <td className="py-1 px-2">{r.pos || ""}</td>
                  <td className="py-1 px-2">{r.team || ""}</td>
                  <td className="py-1 px-2 whitespace-nowrap">{r.target_round || ""}</td>
                  <td className="py-1 px-2">{r.upside || (view === 'busts' ? 'Bust risk' : view === 'sleepers' ? 'Sleeper' : '')}</td>
                  <td className="py-1 px-2 text-gray-700">{r.rationale || expert.expert_consensus?.rationale || ""}</td>
                  <td className="py-1 px-2">
                    <div className="flex flex-wrap gap-1">
                      {adp && (
                        <span className={`px-2 py-0.5 rounded text-xs ${adp.positive ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>{adp.text}</span>
                      )}
                      {riskChip && (
                        <span className={`px-2 py-0.5 rounded text-xs ${riskChip.level === 'high' ? 'bg-red-100 text-red-800' : 'bg-yellow-100 text-yellow-800'}`}>{riskChip.text}</span>
                      )}
                    </div>
                  </td>
                </tr>
              );
            })}
            {rows.length === 0 && (
              <tr><td colSpan={7} className="py-4 text-center text-gray-500">No matches</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// Position Strategy - dense tables per position
function PositionStrategy({ data }) {
  const ps = data.position_strategy;
  const [open, setOpen] = useState({}); // key: `${posKey}::${tierKey}` => boolean

  const sections = [
    { key: 'quarterback', label: 'Quarterback' },
    { key: 'running_back', label: 'Running Back' },
    { key: 'wide_receiver', label: 'Wide Receiver' },
    { key: 'tight_end', label: 'Tight End' },
  ];

  const toggle = (id) => setOpen((prev) => ({ ...prev, [id]: !prev[id] }));

  return (
    <div className="p-4">
      <div className="space-y-6">
        {sections.map((sec) => {
          const block = ps[sec.key];
          if (!block) return null;

          const tierRows = [];
          if (block.tiers) {
            Object.entries(block.tiers).forEach(([tierKey, obj]) => {
              tierRows.push({ id: `${sec.key}::${tierKey}`, rawTier: tierKey, tier: tierKey.replace(/_/g, ' '), players: (obj.players || []).join(', '), analysis: obj.analysis || '' });
            });
          }

          return (
            <div key={sec.key} className="border rounded-lg">
              <div className="px-3 py-2 border-b font-semibold">{sec.label}</div>
              <div className="p-3 grid md:grid-cols-4 gap-3">
                <div className="md:col-span-3 overflow-x-auto">
                  <table className="min-w-[800px] w-full text-sm">
                    <thead>
                      <tr className="text-left text-gray-600 border-b">
                        <th className="py-1 px-2">Tier</th>
                        <th className="py-1 px-2">Players</th>
                        <th className="py-1 px-2 w-24">Details</th>
                      </tr>
                    </thead>
                    <tbody>
                      {tierRows.map((row) => (
                        <React.Fragment key={row.id}>
                          <tr className="border-b last:border-b-0">
                            <td className="py-1 px-2 whitespace-nowrap font-medium">{row.tier}</td>
                            <td className="py-1 px-2">{row.players}</td>
                            <td className="py-1 px-2">
                              <button className="text-blue-600 hover:underline text-xs" onClick={() => toggle(row.id)}>
                                {open[row.id] ? 'Hide' : 'Show'}
                              </button>
                            </td>
                          </tr>
                          {open[row.id] && (
                            <tr className="border-b last:border-b-0 bg-gray-50">
                              <td colSpan={3} className="py-2 px-2 text-gray-700">
                                <div className="text-xs uppercase text-gray-500 mb-1">Analysis</div>
                                <div className="text-sm">{row.analysis || 'No analysis available.'}</div>
                              </td>
                            </tr>
                          )}
                        </React.Fragment>
                      ))}
                      {tierRows.length === 0 && (
                        <tr><td colSpan={3} className="py-2 text-gray-500">No tiers available</td></tr>
                      )}
                    </tbody>
                  </table>
                </div>
                <div className="md:col-span-1">
                  <div className="bg-gray-50 border rounded p-2 mb-2">
                    <div className="text-xs uppercase text-gray-500 mb-1">Overview</div>
                    <div className="text-sm text-gray-700">{block.overview}</div>
                  </div>
                  {block.when_to_draft && (
                    <div className="bg-blue-50 border border-blue-200 rounded p-2 mb-2">
                      <div className="text-xs uppercase text-blue-700 mb-1">When to Draft</div>
                      <ul className="list-disc ml-4 text-sm text-blue-800 space-y-1">
                        {Object.entries(block.when_to_draft).map(([k,v]) => (
                          <li key={k}><span className="font-medium mr-1">{k.replace(/_/g,' ')}:</span>{v}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                  {block.draft_approaches && (
                    <div className="bg-green-50 border border-green-200 rounded p-2">
                      <div className="text-xs uppercase text-green-700 mb-1">Draft Approaches</div>
                      <ul className="list-disc ml-4 text-sm text-green-800 space-y-1">
                        {Object.entries(block.draft_approaches).map(([k,v]) => (
                          <li key={k}><span className="font-medium mr-1">{k.replace(/_/g,' ')}:</span>{v}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </div>
              {block.key_insights && (
                <div className="px-3 pb-3">
                  <div className="text-xs uppercase text-gray-500 mb-1">Key Insights</div>
                  <div className="grid md:grid-cols-2 gap-2">
                    {block.key_insights.map((ins, idx) => (
                      <div key={idx} className="text-sm bg-gray-50 border rounded px-2 py-1">{ins}</div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

// Macro Strategy tab: trends, windows, tiers & stats
function MacroStrategy({ league }) {
  const [lk, setLk] = useState(league || 'LOONGI');
  useEffect(()=>{ setLk(league || 'LOONGI'); }, [league]);

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ['macro-strategy', lk],
    queryFn: async () => {
      const r = await fetch(`${BACKEND_URL}/api/draftprep/macro-strategy?league=${encodeURIComponent(lk)}`);
      if (!r.ok) throw new Error('Failed to load macro strategy');
      return r.json();
    }
  });

  if (isLoading) return <div className="p-6 text-gray-600">Loading macro strategy…</div>;
  if (isError) return <div className="p-6 text-red-600">Failed to load macro strategy</div>;

  const stats = data.statistics || {};

  return (
    <div className="p-6">
      <div className="flex items-center justify-between mb-3">
        <h2 className="text-2xl font-bold text-gray-900">Macro Draft Strategy</h2>
        <div className="flex items-center gap-2">
          <span className="text-sm text-gray-600">League:</span>
          <select value={lk} onChange={(e)=>setLk(e.target.value)} className="border rounded px-2 py-1 text-sm">
            {['LOONGI','LOEG'].map((x)=>(<option key={x} value={x}>{x}</option>))}
          </select>
          <button onClick={()=>refetch()} className="px-2 py-1 border rounded text-sm">Refresh</button>
        </div>
      </div>

      {/* Macro bullets */}
      <div className="grid md:grid-cols-3 gap-3 mb-4">
        <div className="md:col-span-2 bg-blue-50 border border-blue-200 rounded p-3">
          <div className="text-xs uppercase text-blue-700 mb-1">Key Guidance</div>
          <ul className="list-disc ml-4 text-sm text-blue-900 space-y-1">
            {(data.macro?.bullets || []).map((b, i) => (<li key={i}>{b}</li>))}
          </ul>
        </div>
        <div className="bg-gray-50 border rounded p-3">
          <div className="text-xs uppercase text-gray-500 mb-1">At-a-glance Stats</div>
          <div className="text-sm text-gray-700 space-y-1">
            <div>Total Keepers: <span className="font-semibold">{stats.total_keepers ?? 0}</span></div>
            <div>Rounds Analyzed: <span className="font-semibold">{stats.rounds_analyzed ?? 0}</span></div>
            <div>Keeper Pos Totals: <span className="font-mono">{JSON.stringify(stats.by_pos_totals || {})}</span></div>
          </div>
        </div>
      </div>

      {/* Position Windows */}
      <div className="mb-4">
        <div className="text-sm font-semibold mb-1">Position Windows</div>
        <div className="overflow-x-auto">
          <table className="min-w=[600px] w-full text-sm">
            <thead>
              <tr className="text-left text-gray-600 border-b">
                <th className="py-1 px-2">Position</th>
                <th className="py-1 px-2">Recommended Rounds</th>
                <th className="py-1 px-2">Notes</th>
              </tr>
            </thead>
            <tbody>
              {(data.position_windows || []).map((w, i) => (
                <tr key={i} className="border-b last:border-b-0">
                  <td className="py-1 px-2 font-medium">{w.position}</td>
                  <td className="py-1 px-2">{w.recommended_rounds}</td>
                  <td className="py-1 px-2 text-gray-700">{w.notes}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Keeper Impact */}
      <div className="mb-4">
        <div className="text-sm font-semibold mb-1">Keeper Impact by Round</div>
        <div className="overflow-x-auto">
          <table className="min-w-[700px] w-full text-sm">
            <thead>
              <tr className="text-left text-gray-600 border-b">
                <th className="py-1 px-2">Round</th>
                <th className="py-1 px-2">Total Keepers</th>
                <th className="py-1 px-2">RB</th>
                <th className="py-1 px-2">WR</th>
                <th className="py-1 px-2">QB</th>
                <th className="py-1 px-2">TE</th>
                <th className="py-1 px-2">Pressure Index</th>
              </tr>
            </thead>
            <tbody>
              {(data.keeper_impact_by_round || []).map((rd) => (
                <tr key={rd.round} className="border-b last:border-b-0">
                  <td className="py-1 px-2 font-medium">{rd.round}</td>
                  <td className="py-1 px-2">{rd.total_keepers}</td>
                  <td className="py-1 px-2">{rd.by_pos.RB}</td>
                  <td className="py-1 px-2">{rd.by_pos.WR}</td>
                  <td className="py-1 px-2">{rd.by_pos.QB}</td>
                  <td className="py-1 px-2">{rd.by_pos.TE}</td>
                  <td className="py-1 px-2">{rd.pressure_index}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Round Recommendations */}
      <div>
        <div className="text-sm font-semibold mb-1">Round Recommendations (Your Slot #{data.pick_position})</div>
        <div className="overflow-x-auto">
          <table className="min-w-[800px] w-full text-sm">
            <thead>
              <tr className="text-left text-gray-600 border-b">
                <th className="py-1 px-2">Round</th>
                <th className="py-1 px-2">Your Pick</th>
                <th className="py-1 px-2">Recommended Positions</th>
                <th className="py-1 px-2">Likely Runs</th>
                <th className="py-1 px-2">Notes</th>
              </tr>
            </thead>
            <tbody>
              {(data.round_recommendations || []).map((r) => (
                <tr key={r.round} className="border-b last:border-b-0">
                  <td className="py-1 px-2 font-medium">{r.round}</td>
                  <td className="py-1 px-2">{r.your_pick}</td>
                  <td className="py-1 px-2">{(r.recommended_positions || []).join(', ')}</td>
                  <td className="py-1 px-2">{(r.likely_runs || []).join(', ') || '—'}</td>
                  <td className="py-1 px-2 text-gray-700">{r.notes}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}


function PlayersToAvoid({ data }) {
  const riskData = data.risk_assessment;
  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">Players to Avoid</h2>
      
      <div className="space-y-6">
        <div>
          <h3 className="text-lg font-semibold text-red-700 mb-4">High Risk - Avoid Entirely</h3>
          <div className="space-y-3">
            {riskData.high_risk_avoid.map((player, idx) => (
              <div key={idx} className="border border-red-200 rounded-lg p-4 bg-red-50">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-semibold text-red-900">
                    {player.player} ({player.nfl_team} {player.position})
                  </h4>
                  <span className="bg-red-100 text-red-800 px-2 py-1 rounded text-xs font-semibold">
                    {player.risk_level}
                  </span>
                </div>
                <div className="text-sm text-red-800 mb-1">
                  <strong>Issue:</strong> {player.issue}
                </div>
                <div className="text-sm text-red-700 mb-2">
                  <strong>Impact:</strong> {player.fantasy_impact}
                </div>
                <div className="text-xs text-red-600">
                  <strong>Recommendation:</strong> {player.recommendation}
                </div>
              </div>
            ))}
          </div>
        </div>

        <div>
          <h3 className="text-lg font-semibold text-yellow-700 mb-4">Medium Risk - Proceed with Caution</h3>
          <div className="space-y-3">
            {riskData.medium_risk.map((player, idx) => (
              <div key={idx} className="border border-yellow-200 rounded-lg p-4 bg-yellow-50">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-semibold text-yellow-900">
                    {player.player} ({player.nfl_team} {player.position})
                  </h4>
                  <span className="bg-yellow-100 text-yellow-800 px-2 py-1 rounded text-xs font-semibold">
                    {player.risk_level}
                  </span>
                </div>
                <div className="text-sm text-yellow-800 mb-1">
                  <strong>Issue:</strong> {player.issue}
                </div>
                <div className="text-sm text-yellow-700 mb-2">
                  <strong>Impact:</strong> {player.fantasy_impact}
                </div>
                <div className="text-xs text-yellow-600">
                  <strong>Recommendation:</strong> {player.recommendation}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

function OpponentTendencies({ data }) {
  const opponents = data.opponents.team_tendencies;
  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">Opponent Tendencies</h2>
      <div className="space-y-4">
        {opponents.map((team, idx) => (
          <div key={idx} className="border rounded-lg p-4">
            <div className="flex items-center justify-between mb-3">
              <h3 className="font-semibold text-gray-900">{team.team}</h3>
              <span className="text-sm text-gray-500">Pick #{team.pick}</span>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
              <div>
                <div className="font-medium text-gray-700">Keepers</div>
                <div className="text-gray-600">{team.keepers.join(", ")}</div>
              </div>
              <div>
                <div className="font-medium text-gray-700">Primary Need</div>
                <div className="text-gray-600">{team.primary_need}</div>
              </div>
              <div>
                <div className="font-medium text-gray-700">Run Risk</div>
                <div className="text-gray-600">{team.run_risk}</div>
              </div>
            </div>
            <div className="mt-2 text-sm text-gray-600">
              <strong>Strategy:</strong> {team.strategy}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function StacksCorrelation({ data }) {
  const stacks = data.stacks;
  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">Stacks & Correlation</h2>
      
      <div className="space-y-6">
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Recommended Stacks</h3>
          <div className="space-y-3">
            {stacks.recommended_stacks.map((stack, idx) => (
              <div key={idx} className="border border-blue-200 rounded-lg p-4 bg-blue-50">
                <h4 className="font-semibold text-blue-900 mb-2">{stack.name}</h4>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                  <div>
                    <div className="font-medium text-blue-700">Cost</div>
                    <div className="text-blue-600">{stack.cost}</div>
                  </div>
                  <div>
                    <div className="font-medium text-blue-700">Correlation</div>
                    <div className="text-blue-600">{stack.correlation_factor}</div>
                  </div>
                  <div>
                    <div className="font-medium text-blue-700">Type</div>
                    <div className="text-blue-600">{stack.type}</div>
                  </div>
                </div>
                <div className="mt-2 text-sm text-blue-800">{stack.upside}</div>
              </div>
            ))}
          </div>
        </div>

        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Handcuff Priorities</h3>
          <div className="space-y-3">
            {stacks.handcuff_priorities.map((handcuff, idx) => (
              <div key={idx} className="border border-green-200 rounded-lg p-4 bg-green-50">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-semibold text-green-900">
                    {handcuff.starter} → {handcuff.handcuff}
                  </h4>
                  <span className="bg-green-100 text-green-800 px-2 py-1 rounded text-xs font-semibold">
                    {handcuff.priority}
                  </span>
                </div>
                <div className="text-sm text-green-800">{handcuff.rationale}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

function DepthCharts({ data }) {
  const { data: dc, isLoading, isError, refetch } = useQuery({
    queryKey: ['fp-depth-charts'],
    queryFn: async () => {
      const r = await fetch(`${BACKEND_URL}/api/draftprep/fantasypros-depth-charts`);
      if (!r.ok) throw new Error('Failed to load depth charts');
      return r.json();
    }
  });

  const [q, setQ] = useState('');
  const [team, setTeam] = useState('ALL');
  const [pos, setPos] = useState('ALL');

  const columns = dc?.columns || [];

  // Heuristic to detect likely team and position columns
  const teamCol = useMemo(() => columns.find(c => /team/i.test(c)) || null, [columns]);
  const posCol = useMemo(() => columns.find(c => /pos/i.test(c)) || null, [columns]);

  const teamOptions = useMemo(() => {
    if (!dc?.rows || !teamCol) return [];
    const s = new Set();
    dc.rows.forEach(r => { if (r[teamCol]) s.add(r[teamCol]); });
    return Array.from(s).sort();
  }, [dc, teamCol]);

  const posOptions = useMemo(() => {
    if (!dc?.rows || !posCol) return [];
    const s = new Set();
    dc.rows.forEach(r => { if (r[posCol]) s.add(r[posCol]); });
    return Array.from(s).sort();
  }, [dc, posCol]);

  const rows = useMemo(() => {
    let r = dc?.rows || [];
    const ql = q.trim().toLowerCase();
    if (teamCol && team !== 'ALL') r = r.filter(row => String(row[teamCol] || '') === team);
    if (posCol && pos !== 'ALL') r = r.filter(row => String(row[posCol] || '') === pos);
    if (ql) {
      r = r.filter(row => Object.values(row).some(v => String(v || '').toLowerCase().includes(ql)));
    }
    return r;
  }, [dc, q, team, pos, teamCol, posCol]);

  if (isLoading) return <div className="p-6 text-gray-600">Loading depth charts...</div>;
  if (isError) return <div className="p-6 text-red-600">Failed to load depth charts</div>;

  return (
    <div className="p-6">
      <div className="flex items-center justify-between mb-3">
        <h2 className="text-2xl font-bold text-gray-900">Depth Charts</h2>
        <div className="flex items-center gap-2">
          {teamCol && (
            <select value={team} onChange={(e)=>setTeam(e.target.value)} className="border rounded px-2 py-1 text-sm">
              <option value="ALL">All Teams</option>
              {teamOptions.map((t) => (<option key={t} value={t}>{t}</option>))}
            </select>
          )}
          {posCol && (
            <select value={pos} onChange={(e)=>setPos(e.target.value)} className="border rounded px-2 py-1 text-sm">
              <option value="ALL">All Positions</option>
              {posOptions.map((p) => (<option key={p} value={p}>{p}</option>))}
            </select>
          )}
          <input value={q} onChange={(e)=>setQ(e.target.value)} placeholder="Search..." className="border rounded px-2 py-1 text-sm" />
          <button onClick={()=>refetch()} className="px-2 py-1 border rounded text-sm">Refresh</button>
        </div>
      </div>

      <div className="overflow-auto">
        <table className="min-w-[1000px] w-full text-sm">
          <thead>
            <tr className="text-left text-gray-600 border-b">
              {columns.map((c)=> (
                <th key={c} className="py-1 px-2">{c}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, idx) => (
              <tr key={idx} className="border-b last:border-b-0">
                {columns.map((c) => (
                  <td key={c} className="py-1 px-2 whitespace-nowrap">{row[c]}</td>
                ))}
              </tr>
            ))}
            {rows.length === 0 && (
              <tr><td colSpan={columns.length} className="py-3 text-center text-gray-500">No matching rows</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function PlatformGaps({ data }) {
  const gaps = data.platform_gaps;
  
  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">Platform ADP Gaps</h2>
      
      <div className="space-y-6">
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">ESPN Values</h3>
          <div className="space-y-3">
            {gaps.espn_values.map((player, idx) => (
              <div key={idx} className="border border-orange-200 rounded-lg p-4 bg-orange-50">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-semibold text-orange-900">
                    {player.player} ({player.nfl_team} {player.position})
                  </h4>
                  <div className="text-right">
                    <div className="text-sm text-orange-700">Gap: +{player.gap}</div>
                    <div className="text-xs text-orange-600">ESPN: {player.espn_adp}</div>
                  </div>
                </div>
                <p className="text-sm text-orange-800">{player.rationale}</p>
              </div>
            ))}
          </div>
        </div>

        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Yahoo Values</h3>
          <div className="space-y-3">
            {gaps.yahoo_values.map((player, idx) => (
              <div key={idx} className="border border-purple-200 rounded-lg p-4 bg-purple-50">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-semibold text-purple-900">
                    {player.player} ({player.nfl_team} {player.position})
                  </h4>
                  <div className="text-right">
                    <div className="text-sm text-purple-700">Gap: {player.gap > 0 ? '+' : ''}{player.gap}</div>
                    <div className="text-xs text-purple-600">Yahoo: {player.yahoo_adp}</div>
                  </div>
                </div>
                <p className="text-sm text-purple-800">{player.rationale}</p>
              </div>
            ))}
          </div>
        </div>

        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Sleeper Values</h3>
          <div className="space-y-3">
            {gaps.sleeper_values.map((player, idx) => (
              <div key={idx} className="border border-indigo-200 rounded-lg p-4 bg-indigo-50">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-semibold text-indigo-900">
                    {player.player} ({player.nfl_team} {player.position})
                  </h4>
                  <div className="text-right">
                    <div className="text-sm text-indigo-700">Gap: +{player.gap}</div>
                    <div className="text-xs text-indigo-600">Sleeper: {player.sleeper_adp}</div>
                  </div>
                </div>
                <p className="text-sm text-indigo-800">{player.rationale}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

function RiskMatrix({ data }) {
  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">Risk Matrix</h2>
      <div className="text-center py-12 text-gray-500">
        Comprehensive risk analysis matrix coming soon...
      </div>
    </div>
  );
}

function DraftDayMode({ data }) {
  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">Draft Day Mode</h2>
      <div className="text-center py-12 text-gray-500">
        Live draft day tools and analytics coming soon...
      </div>
    </div>
  );
}

// FantasyPros Rankings Tab - parses via backend endpoint
function FantasyProsRankings() {
  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["fp-rankings"],
    queryFn: async () => {
      const res = await fetch(`${BACKEND_URL}/api/draftprep/fantasypros-rankings`);
      if (!res.ok) throw new Error("Failed to load rankings");
      return res.json();
    },
  });

  const [sort, setSort] = useState({ key: null, dir: 'asc' });
  const [q, setQ] = useState("");

  const columns = data?.columns || [];
  const rows = useMemo(() => {
    let r = data?.rows || [];
    const ql = q.trim().toLowerCase();
    if (ql) {
      r = r.filter((row) => Object.values(row).some((v) => String(v || '').toLowerCase().includes(ql)));
    }
    if (sort.key) {
      const key = sort.key;
      const dir = sort.dir === 'asc' ? 1 : -1;
      r = [...r].sort((a,b) => {
        const av = a[key] ?? '';
        const bv = b[key] ?? '';
        const an = Number(av);
        const bn = Number(bv);
        const numSort = !Number.isNaN(an) && !Number.isNaN(bn);
        if (numSort) return (an - bn) * dir;
        return String(av).localeCompare(String(bv)) * dir;
      });
    }
    return r;
  }, [data, sort, q]);

  const toggleSort = (key) => {
    setSort((s) => {
      if (s.key !== key) return { key, dir: 'asc' };
      return { key, dir: s.dir === 'asc' ? 'desc' : 'asc' };
    });
  };

  if (isLoading) return <div className="p-6 text-gray-600">Loading rankings...</div>;
  if (isError) return <div className="p-6 text-red-600">Failed to load rankings</div>;

  // Compute ADP delta columns and conditional styling helpers
  const adpLikeCols = (columns || []).filter((c) => /adp|ecr|delta|diff/i.test(c));
  const isDeltaCol = (c) => /delta|diff/i.test(c);

  return (
    <div className="p-4">
      <div className="flex items-center justify-between mb-2">
        <div className="text-sm text-gray-600">Source: FantasyPros CSV • Rows: {data?.count || 0}</div>
        <div className="flex items-center gap-2">
          <input value={q} onChange={(e)=>setQ(e.target.value)} placeholder="Search..." className="border rounded px-2 py-1 text-sm" />
          <button onClick={() => refetch()} className="px-2 py-1 border rounded text-sm">Refresh</button>
        </div>
      </div>
      <div className="overflow-auto">
        <table className="min-w-[1000px] w-full text-sm">
          <thead>
            <tr className="text-left text-gray-600 border-b">
              {columns.map((c) => (
                <th key={c} className="py-1 px-2 cursor-pointer select-none" onClick={() => toggleSort(c)}>
                  <div className="flex items-center gap-1">
                    <span>{c}</span>
                    {sort.key === c && <span className="text-xs">{sort.dir === 'asc' ? '▲' : '▼'}</span>}
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, idx) => (
              <tr key={idx} className="border-b last:border-b-0">
                {columns.map((c) => {
                  const raw = row[c];
                  const valNum = Number(raw);
                  const isNum = !Number.isNaN(valNum);
                  const delta = isDeltaCol(c) ? valNum : null;
                  const deltaClass = delta == null ? '' : delta > 0 ? 'bg-green-50 text-green-800' : delta < 0 ? 'bg-red-50 text-red-800' : 'bg-gray-50 text-gray-700';
                  const cellClass = isDeltaCol(c) ? `font-semibold ${deltaClass}` : '';
                  return (
                    <td key={c} className={`py-1 px-2 whitespace-nowrap ${cellClass}`}>
                      {raw}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {/* Legend for conditional formatting */}
      <div className="mt-2 text-xs text-gray-600 flex items-center gap-2">
        <span className="px-1 rounded bg-green-50 text-green-800">Positive Δ</span>
        <span className="px-1 rounded bg-red-50 text-red-800">Negative Δ</span>
        <span className="px-1 rounded bg-gray-50 text-gray-700">Neutral</span>
      </div>
    </div>
  );
}