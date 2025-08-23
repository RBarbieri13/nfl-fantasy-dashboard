import React from "react";

export const PlayerStatCell = ({ player, zoomLevel, selectedStats }) => {
  if (!player) {
    return (
      <div className="px-1 py-1 text-center w-full">
        <div className="text-gray-400 text-xs">BYE</div>
      </div>
    );
  }

  // Get stat value based on stat ID
  const getStatValue = (statId) => {
    switch (statId) {
      case 'fantasyPoints':
        return (player.fantasyPoints || 0).toFixed(1);
      case 'opponent':
        return player.opponent ? `${player.isHome ? 'vs' : '@'}${player.opponent}` : '-';
      case 'gameResult':
        return player.gameResult?.result || '-';
      case 'passCompAtt':
        return `${player.passing?.completions || 0}/${player.passing?.attempts || 0}`;
      case 'passYards':
        return player.passing?.yards || 0;
      case 'passTD':
        return player.passing?.touchdowns || 0;
      case 'passInt':
        return player.passing?.interceptions || 0;
      case 'passRating':
        return (player.passing?.rating || 0).toFixed(1);
      case 'rushAtt':
        return player.rushing?.attempts || 0;
      case 'rushYards':
        return player.rushing?.yards || 0;
      case 'rushTD':
        return player.rushing?.touchdowns || 0;
      case 'rushLong':
        return player.rushing?.longRush || 0;
      case 'recTargets':
        return player.receiving?.targets || 0;
      case 'recCatches':
        return player.receiving?.receptions || 0;
      case 'recYards':
        return player.receiving?.yards || 0;
      case 'recTD':
        return player.receiving?.touchdowns || 0;
      case 'recLong':
        return player.receiving?.longReception || 0;
      case 'targetShare':
        return '12%'; // Mock data
      case 'redZone':
        return `${(player.receiving?.targets || 0) > 5 ? '2' : '1'}/${(player.rushing?.attempts || 0) > 10 ? '1' : '0'}`;
      case 'snapCount':
        return Math.floor(Math.random() * 40) + 30; // Mock data
      case 'snapPct':
        return `${Math.floor(Math.random() * 30) + 60}%`; // Mock data
      default:
        return '-';
    }
  };

  // Get color for specific stats
  const getStatColor = (statId, value) => {
    if (statId === 'fantasyPoints') {
      const numValue = parseFloat(value);
      if (numValue >= 20) return 'text-green-700 font-bold';
      if (numValue >= 15) return 'text-green-600 font-semibold';
      if (numValue >= 10) return 'text-yellow-600 font-medium';
      if (numValue >= 5) return 'text-orange-600';
      return 'text-red-600';
    }
    
    if (statId === 'gameResult') {
      if (value === 'W') return 'text-green-600';
      if (value === 'L') return 'text-red-600';
      return 'text-gray-500';
    }
    
    return 'text-gray-800';
  };

  // Responsive sizing based on zoom level and number of stats
  const getTextSize = () => {
    if (selectedStats.length > 6) {
      return zoomLevel === 'compact' ? 'text-xs' : 'text-xs';
    }
    
    switch (zoomLevel) {
      case 'compact': return 'text-xs';
      case 'expanded': return 'text-sm';
      default: return 'text-xs';
    }
  };

  const getPadding = () => {
    if (selectedStats.length > 6) {
      return 'px-0.5 py-1';
    }
    
    switch (zoomLevel) {
      case 'compact': return 'px-1 py-1';
      case 'expanded': return 'px-2 py-1.5';
      default: return 'px-1 py-1';
    }
  };

  // For collapsed view, show only fantasy points
  if (selectedStats.length === 1 && selectedStats[0] === 'fantasyPoints') {
    const fpValue = getStatValue('fantasyPoints');
    return (
      <div className={`${getPadding()} text-center`}>
        <div className={`${getStatColor('fantasyPoints', fpValue)} font-mono font-bold ${getTextSize()}`}>
          {fpValue}
        </div>
      </div>
    );
  }

  return (
    <div className={`${getPadding()} w-full`}>
      <div 
        className={`grid gap-0.5 ${getTextSize()}`} 
        style={{ gridTemplateColumns: `repeat(${selectedStats.length}, 1fr)` }}
      >
        {selectedStats.map((statId, index) => {
          const value = getStatValue(statId);
          const color = getStatColor(statId, value);
          
          return (
            <div key={statId} className="text-center">
              <div className={`font-mono font-medium truncate ${color}`} title={`${statId}: ${value}`}>
                {value}
              </div>
            </div>
          );
        })}
      </div>
      
      {/* Additional context for expanded view with fewer stats */}
      {zoomLevel === 'expanded' && selectedStats.length <= 4 && (
        <div className="mt-0.5 text-xs text-gray-500 text-center">
          {player.opponent && (
            <span className="font-mono">
              {player.isHome ? 'vs' : '@'}{player.opponent}
              {player.gameResult && (
                <span className={`ml-1 ${player.gameResult.result === 'W' ? 'text-green-600' : 'text-red-600'}`}>
                  {player.gameResult.result}
                </span>
              )}
            </span>
          )}
        </div>
      )}
    </div>
  );
};