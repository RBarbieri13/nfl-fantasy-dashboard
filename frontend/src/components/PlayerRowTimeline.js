import React, { useState, useEffect } from "react";
import { PlayerStatCell } from "./PlayerStatCell";
import { PlayerQuickCard } from "./PlayerQuickCard";

export const PlayerRowTimeline = ({ data, collapsedWeeks, toggleWeekCollapse, selectedStats }) => {
  const { timeline, weeks, team } = data;
  const [zoomLevel, setZoomLevel] = useState('normal');
  const [quickOpen, setQuickOpen] = useState(false);
  const [quickPlayerKey, setQuickPlayerKey] = useState(null);

  useEffect(() => {
    const handleResize = () => {
      const width = window.innerWidth;
      const actualWidth = window.screen.width;
      const zoomRatio = width / actualWidth;
      if (width < 1200 || zoomRatio > 1.2) setZoomLevel('compact');
      else if (width > 1600 && zoomRatio < 0.9) setZoomLevel('expanded');
      else setZoomLevel('normal');
    };
    handleResize();
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  // Combine all players
  const getAllPlayers = () => {
    const playerMap = new Map();
    weeks.forEach(week => {
      const weekData = timeline[`week_${week}`];
      if (weekData?.players) {
        ['QB', 'RB', 'WR', 'TE'].forEach(position => {
          if (weekData.players[position]) {
            weekData.players[position].forEach(player => {
              const key = `${player.name}-${position}`;
              if (!playerMap.has(key)) {
                playerMap.set(key, { ...player, position, sortOrder: getSortOrder(position, player.name) });
              }
            });
          }
        });
      }
    });
    return Array.from(playerMap.values()).sort((a, b) => a.sortOrder - b.sortOrder);
  };

  const getSortOrder = (position, name) => {
    const positionOrder = { QB: 0, RB: 100, WR: 200, TE: 300 };
    const baseOrder = positionOrder[position] || 400;
    const nameOrder = name.charCodeAt(0);
    return baseOrder + nameOrder;
  };

  const getPlayerDataForWeek = (player, week) => {
    const weekData = timeline[`week_${week}`];
    if (!weekData?.players?.[player.position]) return null;
    return weekData.players[player.position].find(p => p.name === player.name && p.position === player.position);
  };

  const getColumnWidthStyle = (isCollapsed) => {
    if (isCollapsed) return { width: 50 };
    const perStat = zoomLevel === 'expanded' ? 54 : zoomLevel === 'compact' ? 38 : 46;
    const sidePadding = 16;
    const minWidth = 160;
    const w = Math.max(minWidth, selectedStats.length * perStat + sidePadding);
    return { width: w };
  };

  const getTextSize = () => (zoomLevel === 'compact' ? 'text-[12px]' : 'text-[12px]');

  // Header labels matching the mockup order
  const spreadsheetOrder = ['salary', 'fantasyPoints', 'snapCount', 'rushAtt', 'rushYards', 'rushTD', 'comboAttTgt', 'comboPatRec', 'comboYds', 'comboTD'];
  const spreadsheetLabels = ['$','FPTS','Snaps','ATT','YDS','TD','ATT / TGT','PAT / REC','YDS','TD'];

  const allPlayers = getAllPlayers();
  const visibleWeeks = weeks.filter(week => !collapsedWeeks.has(week));

  const positionColors = { QB: 'border-l-purple-500', RB: 'border-l-green-500', WR: 'border-l-blue-500', TE: 'border-l-orange-500' };

  const openQuickCard = (player) => { setQuickPlayerKey(`${player.name}||${player.position}`); setQuickOpen(true); };

  return (
    <div className="bg-white rounded-lg shadow-lg border border-gray-200 overflow-hidden">
      {/* Header */}
      <div className="bg-gradient-to-r from-gray-800 to-gray-900 text-white px-4 py-3">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold">{team} Timeline</h2>
            <p className="text-gray-300 text-xs mt-0.5">{allPlayers.length} players • {visibleWeeks.length} weeks</p>
          </div>
        </div>
      </div>

      {/* Grid */}
      <div className="overflow-x-auto timeline-scroll">
        <div className="inline-flex min-w-full">
          {/* Frozen Player Column */}
          <div className="flex-none w-48 bg-gray-50 border-r border-gray-300 sticky left-0 z-10">
            <div className="bg-gray-800 text-white px-2.5 py-1.5 border-b border-gray-600">
              <h3 className="font-bold text-xs">PLAYERS</h3>
              <p className="text-xs text-gray-300">{allPlayers.length} Active</p>
            </div>
            <div className="bg-gray-700 text-white px-2.5 py-1 text-[11px] font-medium border-b border-gray-600">Name • Pos</div>
            <div className="divide-y divide-gray-200">
              {allPlayers.map((player, index) => (
                <div key={`${player.name}-${player.position}`} className={`px-3 py-2 border-l-4 min-h-[2.5rem] flex items-center justify-between ${positionColors[player.position] || 'border-l-gray-500'} ${index % 2 === 0 ? 'bg-white' : 'bg-gray-25'} hover:bg-yellow-50`}>
                  <div className="flex-1 min-w-0">
                    <button className="font-semibold text-[11px] leading-4 text-gray-900 truncate underline decoration-dotted hover:text-blue-700" onClick={() => openQuickCard(player)}>{player.name}</button>
                    <div className="flex items-center text-[10px] leading-3 text-gray-600 mt-0.5 gap-1">
                      <span className={`px-1.5 py-0.5 rounded-full text-[10px] font-bold ${player.position === 'QB' ? 'bg-purple-200 text-purple-800' : ''} ${player.position === 'RB' ? 'bg-green-200 text-green-800' : ''} ${player.position === 'WR' ? 'bg-blue-200 text-blue-800' : ''} ${player.position === 'TE' ? 'bg-orange-200 text-orange-800' : ''}`}>{player.position}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Week Columns */}
          <div className="flex">
            {weeks.map((week, weekIndex) => {
              const isCollapsed = collapsedWeeks.has(week);
              const isCenter = weekIndex === Math.floor(weeks.length / 2);
              return (
                <div key={week} className={`flex-none border-r border-gray-200 week-column ${isCenter ? 'bg-blue-50 border-blue-200' : 'bg-white'}`} style={getColumnWidthStyle(isCollapsed)}>
                  {/* Week Header */}
                  <div className={`px-1.5 py-1.5 border-b border-gray-300 cursor-pointer ${isCenter ? 'bg-gradient-to-r from-blue-500 to-blue-600 text-white' : 'bg-gray-100 text-gray-900 hover:bg-gray-200'}`} onClick={() => toggleWeekCollapse(week)}>
                    <div className="text-center">
                      <div className="font-bold text-[11px]">{isCollapsed ? `W${week}` : `Week ${week}`}</div>
                    </div>
                  </div>

                  {/* Column Sub-headers - Spreadsheet style grouping */}
                  {!isCollapsed && (
                    <div className="border-b border-gray-200">
                      {/* Group Row */}
                      <div className="grid gap-0.5 text-[11px] font-semibold text-center">
                        <div className="grid grid-cols-10">
                          <div className="col-span-3"></div>
                          <div className="col-span-3 bg-blue-100 text-blue-800">RUSHING</div>
                          <div className="col-span-4 bg-rose-100 text-rose-800">PASSING / RECEIVING</div>
                        </div>
                      </div>
                      {/* Labels Row */}
                      <div className="bg-gray-800 text-white px-1 py-1 border-t border-gray-600 overflow-hidden">
                        <div className={`grid gap-0.5 ${getTextSize()}`} style={{ gridTemplateColumns: `repeat(${spreadsheetOrder.length}, 1fr)` }}>
                          {spreadsheetLabels.map((label, index) => (
                            <div key={index} className="text-center font-semibold tracking-tight truncate text-[12px] leading-4" title={label}>{label}</div>
                          ))}
                        </div>
                      </div>
                    </div>
                  )}

                  {/* Player Data Rows */}
                  <div className="divide-y divide-gray-100">
                    {allPlayers.map((player, playerIndex) => {
                      const playerWeekData = getPlayerDataForWeek(player, week);
                      return (
                        <div key={`${player.name}-${week}`} className={`min-h-[2.1rem] flex items-center justify-center ${playerIndex % 2 === 0 ? 'bg-white' : 'bg-gray-25'} hover:bg-yellow-50`}>
                          {isCollapsed ? (
                            <div className="text-xs text-gray-700 font-mono">{playerWeekData?.fantasyPoints ? playerWeekData.fantasyPoints.toFixed(1) : '-'}</div>
                          ) : (
                            <PlayerStatCell player={playerWeekData} zoomLevel={zoomLevel} selectedStats={spreadsheetOrder} />
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Player Quick Card */}
      <PlayerQuickCard open={quickOpen} onOpenChange={setQuickOpen} playerKey={quickPlayerKey} timeline={timeline} weeks={weeks} />
    </div>
  );
};