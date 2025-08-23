import React from "react";

export const PlayerStatCell = ({ player, zoomLevel }) => {
  if (!player) {
    return (
      <div className="px-2 py-2 text-center">
        <div className="text-gray-400 text-xs">BYE</div>
      </div>
    );
  }

  const getFantasyColor = (points) => {
    if (!points) return 'text-gray-500';
    if (points >= 20) return 'text-green-700 font-bold';
    if (points >= 15) return 'text-green-600 font-semibold';
    if (points >= 10) return 'text-yellow-600 font-medium';
    if (points >= 5) return 'text-orange-600';
    return 'text-red-600';
  };

  const getPrimaryStats = () => {
    switch (player.position) {
      case 'QB':
        return {
          stat: `${player.passing?.completions || 0}/${player.passing?.attempts || 0}`,
          yards: player.passing?.yards || 0,
          touchdowns: (player.passing?.touchdowns || 0) + (player.rushing?.touchdowns || 0)
        };
      case 'RB':
        return {
          stat: `${player.rushing?.attempts || 0}car`,
          yards: (player.rushing?.yards || 0) + (player.receiving?.yards || 0),
          touchdowns: (player.rushing?.touchdowns || 0) + (player.receiving?.touchdowns || 0)
        };
      case 'WR':
      case 'TE':
        return {
          stat: `${player.receiving?.targets || 0}/${player.receiving?.receptions || 0}`,
          yards: player.receiving?.yards || 0,
          touchdowns: player.receiving?.touchdowns || 0
        };
      default:
        return { stat: '-', yards: 0, touchdowns: 0 };
    }
  };

  const stats = getPrimaryStats();
  const fantasyPoints = player.fantasyPoints || 0;

  // Responsive sizing based on zoom level
  const getTextSize = () => {
    switch (zoomLevel) {
      case 'compact': return 'text-xs';
      case 'expanded': return 'text-sm';
      default: return 'text-xs';
    }
  };

  const getPadding = () => {
    switch (zoomLevel) {
      case 'compact': return 'px-1 py-1';
      case 'expanded': return 'px-3 py-2';
      default: return 'px-2 py-2';
    }
  };

  if (zoomLevel === 'compact') {
    return (
      <div className={`${getPadding()} text-center`}>
        <div className={`${getFantasyColor(fantasyPoints)} font-mono font-bold text-xs`}>
          {fantasyPoints.toFixed(0)}
        </div>
      </div>
    );
  }

  return (
    <div className={`${getPadding()} w-full`}>
      <div className={`grid grid-cols-4 gap-1 ${getTextSize()}`}>
        {/* Primary Stat */}
        <div className="text-center font-mono">
          <div className="font-medium text-gray-800 truncate" title={stats.stat}>
            {stats.stat.length > 6 ? stats.stat.substring(0, 6) : stats.stat}
          </div>
        </div>

        {/* Yards */}
        <div className="text-center font-mono">
          <div className="font-medium text-gray-800">
            {stats.yards}
          </div>
        </div>

        {/* Touchdowns */}
        <div className="text-center font-mono">
          <div className="font-medium text-gray-800">
            {stats.touchdowns}
          </div>
        </div>

        {/* Fantasy Points */}
        <div className="text-center font-mono">
          <div className={getFantasyColor(fantasyPoints)}>
            {fantasyPoints.toFixed(1)}
          </div>
          {fantasyPoints >= 20 && zoomLevel === 'expanded' && (
            <div className="text-xs">🔥</div>
          )}
        </div>
      </div>

      {/* Additional info for expanded view */}
      {zoomLevel === 'expanded' && (
        <div className="mt-1 text-xs text-gray-500 text-center">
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