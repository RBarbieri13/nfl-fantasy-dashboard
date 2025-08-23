import React, { useState, useEffect } from "react";
import { PlayerStatCell } from "./PlayerStatCell";
import { PlayerQuickCard } from "./PlayerQuickCard";

export const PlayerRowTimeline = ({ data, collapsedWeeks, toggleWeekCollapse, selectedStats }) => {
  const { timeline, weeks, team } = data;
  const [zoomLevel, setZoomLevel] = useState('normal');
  const [quickOpen, setQuickOpen] = useState(false);
  const [quickPlayerKey, setQuickPlayerKey] = useState(null);

  // Detect zoom level based on viewport width and browser zoom
  useEffect(() => {
    const handleResize = () => {
      const width = window.innerWidth;
      const actualWidth = window.screen.width;
      const zoomRatio = width / actualWidth;
      
      if (width < 1200 || zoomRatio > 1.2) {
        setZoomLevel('compact');
      } else if (width > 1600 && zoomRatio < 0.9) {
        setZoomLevel('expanded');
      } else {
        setZoomLevel('normal');
      }
    };

    handleResize();
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  // Combine all players from all weeks and create consistent ordering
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
                playerMap.set(key, {
                  ...player,
                  position,
                  sortOrder: getSortOrder(position, player.name)
                });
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
    
    // Add name-based ordering within position
    const nameOrder = name.charCodeAt(0);
    return baseOrder + nameOrder;
  };

  const getPlayerDataForWeek = (player, week) => {
    const weekData = timeline[`week_${week}`];
    if (!weekData?.players?.[player.position]) return null;
    
    return weekData.players[player.position].find(p => 
      p.name === player.name && p.position === player.position
    );
  };

  const getColumnWidthStyle = (isCollapsed) => {
    if (isCollapsed) return { width: 42 };
    const perStat = zoomLevel === 'expanded' ? 50 : zoomLevel === 'compact' ? 36 : 44; // px per stat
    const sidePadding = 16; // header/body padding allowance
    const minWidth = 140;
    const w = Math.max(minWidth, selectedStats.length * perStat + sidePadding);
    return { width: w };
  };

  const getTextSize = () => {
    switch (zoomLevel) {
      case 'compact': return 'text-[12px]';
      case 'expanded': return 'text-[13px]';
      default: return 'text-[12px]';
    }
  };

  // Get stat labels for headers
  const getStatLabels = () => {
    const statLabels = {
      'fantasyPoints': 'FPts',
      'opponent': 'Opp',
      'gameResult': 'W/L',
      'passCompAtt': 'C/A',
      'passYards': 'PYds',
      'passTD': 'PTD',
      'passInt': 'INT',
      'passRating': 'Rate',
      'rushAtt': 'Att',
      'rushYards': 'RYds',
      'rushTD': 'RTD',
      'rushLong': 'Long',
      'recTargets': 'Tgt',
      'recCatches': 'Rec',
      'recYards': 'Yds',
      'recTD': 'TD',
      'recLong': 'Long',
      'targetShare': 'TS%',
      'redZone': 'RZ',
      'snapCount': 'Snaps',
      'snapPct': 'Snap%'
    };
    
    return selectedStats.map(statId => statLabels[statId] || statId);
  };

  const allPlayers = getAllPlayers();
  const visibleWeeks = weeks.filter(week => !collapsedWeeks.has(week));
  const statLabels = getStatLabels();

  const positionColors = {
    QB: 'border-l-purple-500 bg-purple-25',
    RB: 'border-l-green-500 bg-green-25',
    WR: 'border-l-blue-500 bg-blue-25',
    TE: 'border-l-orange-500 bg-orange-25'
  };

  const openQuickCard = (player) => {
    const key = `${player.name}||${player.position}`;
    setQuickPlayerKey(key);
    setQuickOpen(true);
  };

  return (
    <div className="bg-white rounded-lg shadow-lg border border-gray-200 overflow-hidden">
      {/* Compact Header */}
      <div className="bg-gradient-to-r from-gray-800 to-gray-900 text-white px-4 py-3">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold">{team} Timeline</h2>
            <p className="text-gray-300 text-xs mt-0.5">
              {allPlayers.length} players • {visibleWeeks.length} weeks • {selectedStats.length} stats
            </p>
          </div>
          <div className="text-right text-[11px]">
            <div className="text-gray-300 mb-1">Zoom: {zoomLevel}</div>
            <div className="text-2xl font-bold text-blue-400">{visibleWeeks.length}</div>
            <div className="text-xs text-gray-300">WEEKS</div>
          </div>
        </div>
      </div>

      {/* Timeline Table */}
      <div className="overflow-x-auto timeline-scroll">
        <div className="inline-flex min-w-full">
          {/* Frozen Player Column */}
          <div className="flex-none w-40 bg-gray-50 border-r border-gray-300 sticky left-0 z-10">
            {/* Header */}
            <div className="bg-gray-800 text-white px-2.5 py-1.5 border-b border-gray-600">
              <h3 className="font-bold text-xs">PLAYERS</h3>
              <p className="text-xs text-gray-300">{allPlayers.length} Active</p>
            </div>
            
            {/* Player Header */}
            <div className="bg-gray-700 text-white px-2.5 py-1 text-[11px] font-medium border-b border-gray-600">
              <div className="flex justify-between">
                <span>Name • Pos</span>
                <span>#</span>
              </div>
            </div>

            {/* Player Rows */}
            <div className="divide-y divide-gray-200">
              {allPlayers.map((player, index) => (
                <div
                  key={`${player.name}-${player.position}`}
                  className={`px-3 py-2 border-l-4 min-h-[2.5rem] flex items-center justify-between ${positionColors[player.position] || 'border-l-gray-500 bg-gray-25'} ${index % 2 === 0 ? 'bg-white' : 'bg-gray-25'} hover:bg-yellow-50 transition-colors`}
                >
                  <div className="flex-1 min-w-0">
                    <button
                      className="font-semibold text-[11px] leading-4 text-gray-900 truncate underline decoration-dotted hover:text-blue-700"
                      title="Open player quick card"
                      onClick={() => openQuickCard(player)}
                    >
                      {player.name}
                    </button>
                    <div className="flex items-center text-[10px] leading-3 text-gray-600 mt-0.5 gap-1">
                      <span className={`px-1.5 py-0.5 rounded-full text-[10px] font-bold ${player.position === 'QB' ? 'bg-purple-200 text-purple-800' : ''} ${player.position === 'RB' ? 'bg-green-200 text-green-800' : ''} ${player.position === 'WR' ? 'bg-blue-200 text-blue-800' : ''} ${player.position === 'TE' ? 'bg-orange-200 text-orange-800' : ''}`}>
                        {player.position}
                      </span>
                      {player.opponent && (
                        <span className="text-gray-500">• {player.isHome ? 'vs' : '@'}{player.opponent}</span>
                      )}
                    </div>
                  </div>
                  <div className="text-xs text-gray-500 font-mono">#{player.jerseyNumber || '??'}</div>
                </div>
              ))}
            </div>
          </div>

          {/* Week Columns */}
          <div className="flex">
            {weeks.map((week, weekIndex) => {
              const isCollapsed = collapsedWeeks.has(week);
              
              return (
                <div key={week} className={`flex-none border-r border-gray-200 week-column ${weekIndex === Math.floor(weeks.length / 2) ? 'bg-blue-50 border-blue-200' : 'bg-white'}`} style={getColumnWidthStyle(isCollapsed)}>
                  {/* Week Header */}
                  <div
                    className={`px-1.5 py-1.5 border-b border-gray-300 cursor-pointer ${weekIndex === Math.floor(weeks.length / 2) ? 'bg-gradient-to-r from-blue-500 to-blue-600 text-white' : 'bg-gray-100 text-gray-900 hover:bg-gray-200'}`}
                    onClick={() => toggleWeekCollapse(week)}
                  >
                    <div className="text-center">
                      <div className="font-bold text-[11px]">{isCollapsed ? `W${week}` : `Week ${week}`}</div>
                      {!isCollapsed && (
                        <>
                          <div className={`text-xs ${weekIndex === Math.floor(weeks.length / 2) ? 'text-blue-100' : 'text-gray-600'}`}>vs LAC</div>
                          <div className={`text-xs ${weekIndex === Math.floor(weeks.length / 2) ? 'text-blue-100' : 'text-gray-500'}`}>Sun 1:00</div>
                        </>
                      )}
                    </div>
                  </div>

                  {/* Column Sub-headers */}
                  {!isCollapsed && (
                    <div className="bg-gray-800 text-white px-1 py-1 border-b border-gray-600 overflow-hidden">
                      <div className={`grid gap-0.5 ${getTextSize()}`} style={{ gridTemplateColumns: `repeat(${selectedStats.length}, 1fr)` }}>
                        {statLabels.map((label, index) => (
                          <div key={index} className="text-center font-semibold tracking-tight truncate text-[12px] leading-4" title={label}>{label}</div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Player Data Rows */}
                  <div className="divide-y divide-gray-100">
                    {allPlayers.map((player, playerIndex) => {
                      const playerWeekData = getPlayerDataForWeek(player, week);
                      
                      return (
                        <div
                          key={`${player.name}-${week}`}
                          className={`min-h-[2.1rem] flex items-center justify-center ${playerIndex % 2 === 0 ? 'bg-white' : 'bg-gray-25'} hover:bg-yellow-50 transition-colors`}
                        >
                          {isCollapsed ? (
                            <div className="text-xs text-gray-500 font-mono">
                              {playerWeekData?.fantasyPoints ? playerWeekData.fantasyPoints.toFixed(0) : '-'}
                            </div>
                          ) : (
                            <PlayerStatCell 
                              player={playerWeekData} 
                              zoomLevel={zoomLevel}
                              selectedStats={selectedStats}
                            />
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

      {/* Compact Footer */}
      <div className="bg-gray-50 px-4 py-2 border-t border-gray-200">
        <div className="flex justify-between items-center text-xs text-gray-600">
          <div>
            <span className="font-medium">Players:</span> {allPlayers.length} • 
            <span className="font-medium ml-2">Weeks:</span> {visibleWeeks.length} • 
            <span className="font-medium ml-2">Stats:</span> {selectedStats.length}
          </div>
          <div>
            <span className="font-medium">Zoom:</span> {zoomLevel} • 
            <span className="font-medium ml-2">Data Points:</span> {allPlayers.length * visibleWeeks.length * selectedStats.length}
          </div>
        </div>
      </div>

      {/* Player Quick Card Modal */}
      <PlayerQuickCard 
        open={quickOpen}
        onOpenChange={setQuickOpen}
        playerKey={quickPlayerKey}
        timeline={timeline}
        weeks={weeks}
      />
    </div>
  );
};