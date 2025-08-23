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
      
      if (width &lt; 1200 || zoomRatio &gt; 1.2) {
        setZoomLevel('compact');
      } else if (width &gt; 1600 &amp;&amp; zoomRatio &lt; 0.9) {
        setZoomLevel('expanded');
      } else {
        setZoomLevel('normal');
      }
    };

    handleResize();
    window.addEventListener('resize', handleResize);
    return () =&gt; window.removeEventListener('resize', handleResize);
  }, []);

  // Combine all players from all weeks and create consistent ordering
  const getAllPlayers = () => {
    const playerMap = new Map();
    
    weeks.forEach(week =&gt; {
      const weekData = timeline[`week_${week}`];
      if (weekData?.players) {
        ['QB', 'RB', 'WR', 'TE'].forEach(position =&gt; {
          if (weekData.players[position]) {
            weekData.players[position].forEach(player =&gt; {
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
    
    return Array.from(playerMap.values()).sort((a, b) =&gt; a.sortOrder - b.sortOrder);
  };

  const getSortOrder = (position, name) =&gt; {
    const positionOrder = { QB: 0, RB: 100, WR: 200, TE: 300 };
    const baseOrder = positionOrder[position] || 400;
    
    // Add name-based ordering within position
    const nameOrder = name.charCodeAt(0);
    return baseOrder + nameOrder;
  };

  const getPlayerDataForWeek = (player, week) =&gt; {
    const weekData = timeline[`week_${week}`];
    if (!weekData?.players?.[player.position]) return null;
    
    return weekData.players[player.position].find(p =&gt; 
      p.name === player.name &amp;&amp; p.position === player.position
    );
  };

  const getColumnWidth = () =&gt; {
    const baseWidth = selectedStats.length &lt;= 3 ? 'w-24' : selectedStats.length &lt;= 5 ? 'w-32' : 'w-40';
    
    switch (zoomLevel) {
      case 'compact': return selectedStats.length &lt;= 3 ? 'w-20' : 'w-24';
      case 'expanded': return selectedStats.length &lt;= 3 ? 'w-32' : 'w-40';
      default: return baseWidth;
    }
  };

  const getTextSize = () =&gt; {
    switch (zoomLevel) {
      case 'compact': return 'text-xs';
      case 'expanded': return 'text-sm';
      default: return 'text-xs';
    }
  };

  // Get stat labels for headers
  const getStatLabels = () =&gt; {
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
    
    return selectedStats.map(statId =&gt; statLabels[statId] || statId);
  };

  const allPlayers = getAllPlayers();
  const visibleWeeks = weeks.filter(week =&gt; !collapsedWeeks.has(week));
  const statLabels = getStatLabels();

  const positionColors = {
    QB: 'border-l-purple-500 bg-purple-25',
    RB: 'border-l-green-500 bg-green-25',
    WR: 'border-l-blue-500 bg-blue-25',
    TE: 'border-l-orange-500 bg-orange-25'
  };

  const openQuickCard = (player) =&gt; {
    const key = `${player.name}||${player.position}`;
    setQuickPlayerKey(key);
    setQuickOpen(true);
  };

  return (
    &lt;div className="bg-white rounded-lg shadow-lg border border-gray-200 overflow-hidden"&gt;
      {/* Compact Header */}
      &lt;div className="bg-gradient-to-r from-gray-800 to-gray-900 text-white px-4 py-3"&gt;
        &lt;div className="flex items-center justify-between"&gt;
          &lt;div&gt;
            &lt;h2 className="text-xl font-bold"&gt;{team} Timeline&lt;/h2&gt;
            &lt;p className="text-gray-300 text-xs mt-0.5"&gt;
              {allPlayers.length} players • {visibleWeeks.length} weeks • {selectedStats.length} stats
            &lt;/p&gt;
          &lt;/div&gt;
          &lt;div className="text-right text-xs"&gt;
            &lt;div className="text-gray-300 mb-1"&gt;Zoom: {zoomLevel}&lt;/div&gt;
            &lt;div className="text-2xl font-bold text-blue-400"&gt;{visibleWeeks.length}&lt;/div&gt;
            &lt;div className="text-xs text-gray-300"&gt;WEEKS&lt;/div&gt;
          &lt;/div&gt;
        &lt;/div&gt;
      &lt;/div&gt;

      {/* Timeline Table */}
      &lt;div className="overflow-x-auto timeline-scroll"&gt;
        &lt;div className="inline-flex min-w-full"&gt;
          {/* Frozen Player Column */}
          &lt;div className="flex-none w-48 bg-gray-50 border-r-2 border-gray-300 sticky left-0 z-10"&gt;
            {/* Header */}
            &lt;div className="bg-gray-800 text-white px-3 py-2 border-b border-gray-600"&gt;
              &lt;h3 className="font-bold text-xs"&gt;PLAYERS&lt;/h3&gt;
              &lt;p className="text-xs text-gray-300"&gt;{allPlayers.length} Active&lt;/p&gt;
            &lt;/div&gt;
            
            {/* Player Header */}
            &lt;div className="bg-gray-700 text-white px-3 py-1.5 text-xs font-medium border-b border-gray-600"&gt;
              &lt;div className="flex justify-between"&gt;
                &lt;span&gt;Name • Pos&lt;/span&gt;
                &lt;span&gt;#&lt;/span&gt;
              &lt;/div&gt;
            &lt;/div&gt;

            {/* Player Rows */}
            &lt;div className="divide-y divide-gray-200"&gt;
              {allPlayers.map((player, index) =&gt; (
                &lt;div
                  key={`${player.name}-${player.position}`}
                  className={`px-3 py-2 border-l-4 min-h-[2.5rem] flex items-center justify-between ${positionColors[player.position] || 'border-l-gray-500 bg-gray-25'} ${index % 2 === 0 ? 'bg-white' : 'bg-gray-25'} hover:bg-yellow-50 transition-colors`}
                &gt;
                  &lt;div className="flex-1 min-w-0"&gt;
                    &lt;button
                      className="font-semibold text-xs text-gray-900 truncate underline decoration-dotted hover:text-blue-700"
                      title="Open player quick card"
                      onClick={() =&gt; openQuickCard(player)}
                    &gt;
                      {player.name}
                    &lt;/button&gt;
                    &lt;div className="flex items-center text-[10px] text-gray-600 mt-0.5 gap-1"&gt;
                      &lt;span className={`px-1.5 py-0.5 rounded-full text-[10px] font-bold ${player.position === 'QB' ? 'bg-purple-200 text-purple-800' : ''} ${player.position === 'RB' ? 'bg-green-200 text-green-800' : ''} ${player.position === 'WR' ? 'bg-blue-200 text-blue-800' : ''} ${player.position === 'TE' ? 'bg-orange-200 text-orange-800' : ''}`}&gt;
                        {player.position}
                      &lt;/span&gt;
                      {player.opponent &amp;&amp; (
                        &lt;span className="text-gray-500"&gt;• {player.isHome ? 'vs' : '@'}{player.opponent}&lt;/span&gt;
                      )}
                    &lt;/div&gt;
                  &lt;/div&gt;
                  &lt;div className="text-xs text-gray-500 font-mono"&gt;#{player.jerseyNumber || '??'}&lt;/div&gt;
                &lt;/div&gt;
              ))}
            &lt;/div&gt;
          &lt;/div&gt;

          {/* Week Columns */}
          &lt;div className="flex"&gt;
            {weeks.map((week, weekIndex) =&gt; {
              const isCollapsed = collapsedWeeks.has(week);
              
              return (
                &lt;div key={week} className={`flex-none border-r border-gray-200 ${isCollapsed ? 'w-12' : getColumnWidth()} ${weekIndex === Math.floor(weeks.length / 2) ? 'bg-blue-50 border-blue-200' : 'bg-white'}`}&gt;
                  {/* Week Header */}
                  &lt;div
                    className={`px-2 py-2 border-b border-gray-300 cursor-pointer ${weekIndex === Math.floor(weeks.length / 2) ? 'bg-gradient-to-r from-blue-500 to-blue-600 text-white' : 'bg-gray-100 text-gray-900 hover:bg-gray-200'}`}
                    onClick={() =&gt; toggleWeekCollapse(week)}
                  &gt;
                    &lt;div className="text-center"&gt;
                      &lt;div className="font-bold text-xs"&gt;{isCollapsed ? `W${week}` : `Week ${week}`}&lt;/div&gt;
                      {!isCollapsed &amp;&amp; (
                        &lt;&gt;
                          &lt;div className={`text-xs ${weekIndex === Math.floor(weeks.length / 2) ? 'text-blue-100' : 'text-gray-600'}`}&gt;vs LAC&lt;/div&gt;
                          &lt;div className={`text-xs ${weekIndex === Math.floor(weeks.length / 2) ? 'text-blue-100' : 'text-gray-500'}`}&gt;Sun 1:00&lt;/div&gt;
                        &lt;/&gt;
                      )}
                    &lt;/div&gt;
                  &lt;/div&gt;

                  {/* Column Sub-headers */}
                  {!isCollapsed &amp;&amp; (
                    &lt;div className="bg-gray-800 text-white px-1 py-1.5 border-b border-gray-600"&gt;
                      &lt;div className={`grid gap-0.5 ${getTextSize()}`} style={{ gridTemplateColumns: `repeat(${selectedStats.length}, 1fr)` }}&gt;
                        {statLabels.map((label, index) =&gt; (
                          &lt;div key={index} className="text-center font-medium truncate" title={label}&gt;{label}&lt;/div&gt;
                        ))}
                      &lt;/div&gt;
                    &lt;/div&gt;
                  )}

                  {/* Player Data Rows */}
                  &lt;div className="divide-y divide-gray-100"&gt;
                    {allPlayers.map((player, playerIndex) =&gt; {
                      const playerWeekData = getPlayerDataForWeek(player, week);
                      
                      return (
                        &lt;div
                          key={`${player.name}-${week}`}
                          className={`min-h-[2.5rem] flex items-center justify-center ${playerIndex % 2 === 0 ? 'bg-white' : 'bg-gray-25'} hover:bg-yellow-50 transition-colors`}
                        &gt;
                          {isCollapsed ? (
                            &lt;div className="text-xs text-gray-500 font-mono"&gt;
                              {playerWeekData?.fantasyPoints ? playerWeekData.fantasyPoints.toFixed(0) : '-'}
                            &lt;/div&gt;
                          ) : (
                            &lt;PlayerStatCell 
                              player={playerWeekData} 
                              zoomLevel={zoomLevel}
                              selectedStats={selectedStats}
                            /&gt;
                          )}
                        &lt;/div&gt;
                      );
                    })}
                  &lt;/div&gt;
                &lt;/div&gt;
              );
            })}
          &lt;/div&gt;
        &lt;/div&gt;
      &lt;/div&gt;

      {/* Compact Footer */}
      &lt;div className="bg-gray-50 px-4 py-2 border-t border-gray-200"&gt;
        &lt;div className="flex justify-between items-center text-xs text-gray-600"&gt;
          &lt;div&gt;
            &lt;span className="font-medium"&gt;Players:&lt;/span&gt; {allPlayers.length} • 
            &lt;span className="font-medium ml-2"&gt;Weeks:&lt;/span&gt; {visibleWeeks.length} • 
            &lt;span className="font-medium ml-2"&gt;Stats:&lt;/span&gt; {selectedStats.length}
          &lt;/div&gt;
          &lt;div&gt;
            &lt;span className="font-medium"&gt;Zoom:&lt;/span&gt; {zoomLevel} • 
            &lt;span className="font-medium ml-2"&gt;Data Points:&lt;/span&gt; {allPlayers.length * visibleWeeks.length * selectedStats.length}
          &lt;/div&gt;
        &lt;/div&gt;
      &lt;/div&gt;

      {/* Player Quick Card Modal */}
      &lt;PlayerQuickCard 
        open={quickOpen}
        onOpenChange={setQuickOpen}
        playerKey={quickPlayerKey}
        timeline={timeline}
        weeks={weeks}
      /&gt;
    &lt;/div&gt;
  );
};