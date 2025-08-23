import React from "react";
import * as Dialog from "@radix-ui/react-dialog";

export const PlayerQuickCard = ({ open, onOpenChange, playerKey, timeline, weeks }) => {
  if (!playerKey) return null;

  const [name, position] = playerKey.split("||");

  // Collect per-week data for this player across selected weeks
  const perWeek = weeks
    .map((week) => {
      const weekData = timeline[`week_${week}`];
      if (!weekData?.players?.[position]) return null;
      const p = weekData.players[position].find((pl) => pl.name === name);
      if (!p) return null;
      return { week, ...p };
    })
    .filter(Boolean);

  const totals = perWeek.reduce(
    (acc, w) => {
      acc.games += 1;
      acc.fantasyPoints += Number(w.fantasyPoints || 0);
      acc.passYards += Number(w.passing?.yards || 0);
      acc.passTD += Number(w.passing?.touchdowns || 0);
      acc.passInt += Number(w.passing?.interceptions || 0);
      acc.rushYards += Number(w.rushing?.yards || 0);
      acc.rushTD += Number(w.rushing?.touchdowns || 0);
      acc.recYards += Number(w.receiving?.yards || 0);
      acc.recTD += Number(w.receiving?.touchdowns || 0);
      acc.targets += Number(w.receiving?.targets || 0);
      acc.receptions += Number(w.receiving?.receptions || 0);
      return acc;
    },
    {
      games: 0,
      fantasyPoints: 0,
      passYards: 0,
      passTD: 0,
      passInt: 0,
      rushYards: 0,
      rushTD: 0,
      recYards: 0,
      recTD: 0,
      targets: 0,
      receptions: 0,
    }
  );

  const avg = (v) => (totals.games ? v / totals.games : 0);

  const first = perWeek[0] || {};

  const badgeByPos = (pos) => {
    switch (pos) {
      case "QB":
        return "bg-purple-200 text-purple-800";
      case "RB":
        return "bg-green-200 text-green-800";
      case "WR":
        return "bg-blue-200 text-blue-800";
      case "TE":
        return "bg-orange-200 text-orange-800";
      default:
        return "bg-gray-200 text-gray-800";
    }
  };

  return (
    <Dialog.Root open={open} onOpenChange={onOpenChange}>
      <Dialog.Portal>
        <Dialog.Overlay className="fixed inset-0 bg-black/40" />
        <Dialog.Content className="fixed left-1/2 top-14 -translate-x-1/2 w-[540px] max-w-[95vw] rounded-lg bg-white shadow-2xl border border-gray-200">
          {/* Header */}
          <div className="px-4 py-3 border-b border-gray-200 bg-gray-50 flex items-center justify-between">
            <div className="min-w-0">
              <div className="flex items-center gap-2">
                <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${badgeByPos(position)}`}>{position}</span>
                <Dialog.Title className="text-base font-semibold truncate" title={name}>{name}</Dialog.Title>
              </div>
              <div className="text-xs text-gray-600 mt-1">
                {first.team ? `${first.team} ` : ""}
                {first.jerseyNumber ? `#${first.jerseyNumber}` : ""}
                {" "}
                • {totals.games} games in view
              </div>
            </div>
            <Dialog.Close className="text-gray-500 hover:text-gray-800 text-sm px-2 py-1">✕</Dialog.Close>
          </div>

          {/* Body */}
          <div className="p-4 space-y-3">
            {/* Summary Tiles */}
            <div className="grid grid-cols-3 gap-3">
              <div className="rounded-md border border-gray-200 p-3">
                <div className="text-[10px] text-gray-500 uppercase">Avg FPts</div>
                <div className="text-xl font-bold text-gray-900">{avg(totals.fantasyPoints).toFixed(1)}</div>
              </div>
              <div className="rounded-md border border-gray-200 p-3">
                <div className="text-[10px] text-gray-500 uppercase">Usage</div>
                <div className="text-sm text-gray-900">
                  {position === "QB" && (<span>{avg(totals.passYards).toFixed(0)} PYds • {avg(totals.passTD).toFixed(1)} TD • {avg(totals.passInt).toFixed(1)} INT</span>)}
                  {position === "RB" && (<span>{avg(totals.rushYards).toFixed(0)} RYds • {avg(totals.rushTD).toFixed(1)} TD</span>)}
                  {position === "WR" && (<span>{avg(totals.targets).toFixed(1)} Tgt • {avg(totals.receptions).toFixed(1)} Rec • {avg(totals.recYards).toFixed(0)} Yds</span>)}
                  {position === "TE" && (<span>{avg(totals.targets).toFixed(1)} Tgt • {avg(totals.receptions).toFixed(1)} Rec • {avg(totals.recYards).toFixed(0)} Yds</span>)}
                </div>
              </div>
              <div className="rounded-md border border-gray-200 p-3">
                <div className="text-[10px] text-gray-500 uppercase">Totals (in view)</div>
                <div className="text-sm text-gray-900">
                  {totals.fantasyPoints.toFixed(1)} FPts • {totals.games}G
                </div>
              </div>
            </div>

            {/* Sparkline-like list of weeks */}
            <div className="rounded-md border border-gray-200">
              <div className="px-3 py-2 border-b border-gray-200 text-[10px] text-gray-600 uppercase">Recent weeks</div>
              <div className="max-h-52 overflow-y-auto divide-y divide-gray-100">
                {perWeek.length === 0 && (
                  <div className="px-3 py-3 text-sm text-gray-500">No games for selected weeks</div>
                )}
                {perWeek.map((w) => (
                  <div key={w.week} className="px-3 py-2 text-sm flex items-center justify-between">
                    <div className="text-gray-700">Week {w.week} {w.isHome ? 'vs' : '@'} {w.opponent}</div>
                    <div className={`font-mono ${Number(w.fantasyPoints) >= 20 ? 'text-green-700 font-bold' : Number(w.fantasyPoints) >= 10 ? 'text-yellow-600 font-medium' : 'text-red-600'}`}>
                      {Number(w.fantasyPoints || 0).toFixed(1)}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
};