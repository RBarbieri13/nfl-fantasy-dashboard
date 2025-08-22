import React from "react";

export const GridPlayerRow = ({ player, isEven, isCenter }) => {
  const { 
    name, 
    position,
    passing, 
    rushing, 
    receiving, 
    fantasyPoints,
    opponent,
    isHome,
    gameResult,
    jerseyNumber
  } = player;

  // Format player name for maximum density
  const formatName = (fullName) => {
    const parts = fullName.split(' ');
    if (parts.length > 1) {
      return `${parts[0][0]}.${parts[parts.length - 1]}`;
    }
    return fullName.substring(0, 8);
  };

  // Format opponent with result
  const formatOpponent = () => {
    if (!opponent) return '-';
    const prefix = isHome ? 'vs' : '@';
    const result = gameResult?.result || '';
    const score = gameResult ? `${gameResult.teamScore}-${gameResult.opponentScore}` : '';
    return `${prefix}${opponent}`;
  };

  // Get position-based styling
  const getPositionStyle = () => {
    const styles = {
      QB: 'bg-purple-50 border-l-purple-400',
      RB: 'bg-green-50 border-l-green-400', 
      WR: 'bg-blue-50 border-l-blue-400',
      TE: 'bg-orange-50 border-l-orange-400'
    };
    return styles[position] || 'bg-gray-50 border-l-gray-400';
  };

  // Get fantasy points color
  const getFantasyColor = () => {
    if (!fantasyPoints) return 'text-gray-500';
    if (fantasyPoints >= 20) return 'text-green-700 font-bold';
    if (fantasyPoints >= 15) return 'text-green-600 font-semibold';
    if (fantasyPoints >= 10) return 'text-yellow-600 font-medium';
    if (fantasyPoints >= 5) return 'text-orange-600';
    return 'text-red-600';
  };

  // Get game result indicator
  const getResultIcon = () => {
    if (!gameResult) return '';
    return gameResult.result === 'W' ? '✓' : gameResult.result === 'L' ? '✗' : '=';
  };

  const rowClass = `
    ${isEven ? 'bg-white' : 'bg-gray-25'}
    ${isCenter ? 'bg-blue-25' : ''}
    hover:bg-yellow-50 transition-colors duration-150
    border-l-2 ${getPositionStyle()}
  `;

  return (
    <div className={rowClass}>
      <div className="grid grid-cols-12 gap-px text-xs">
        {/* Player Name */}
        <div className="col-span-2 px-2 py-2">
          <div className="font-semibold text-gray-900 truncate" title={name}>
            {formatName(name)}
          </div>
          <div className="text-xs text-gray-500 flex items-center">
            #{jerseyNumber || '??'}
            <span className="ml-1 text-xs">{getResultIcon()}</span>
          </div>
        </div>

        {/* Position */}
        <div className="col-span-1 px-1 py-2 text-center">
          <div className={`
            text-xs font-bold px-1 py-0.5 rounded-full
            ${position === 'QB' ? 'bg-purple-200 text-purple-800' : ''}
            ${position === 'RB' ? 'bg-green-200 text-green-800' : ''}
            ${position === 'WR' ? 'bg-blue-200 text-blue-800' : ''}
            ${position === 'TE' ? 'bg-orange-200 text-orange-800' : ''}
          `}>
            {position}
          </div>
        </div>

        {/* Opponent */}
        <div className="col-span-1 px-1 py-2 text-center">
          <div className="font-mono text-xs text-gray-700">
            {formatOpponent()}
          </div>
          {gameResult && (
            <div className={`text-xs ${gameResult.result === 'W' ? 'text-green-600' : 'text-red-600'}`}>
              {gameResult.teamScore}-{gameResult.opponentScore}
            </div>
          )}
        </div>

        {/* Passing Stats - Completions/Attempts */}
        <div className="col-span-2 px-1 py-2 text-center">
          {passing.attempts > 0 ? (
            <div>
              <div className="font-mono font-medium">
                {passing.completions}/{passing.attempts}
              </div>
              <div className="text-xs text-gray-500">
                {passing.yards}y {passing.interceptions > 0 && `${passing.interceptions}int`}
              </div>
            </div>
          ) : (
            <div className="text-gray-400">-</div>
          )}
        </div>

        {/* Passing/Rushing TDs */}
        <div className="col-span-1 px-1 py-2 text-center">
          <div className="font-mono font-medium">
            {(passing.touchdowns || 0) + (rushing.touchdowns || 0)}
          </div>
          <div className="text-xs text-gray-500">
            {passing.touchdowns > 0 && `${passing.touchdowns}p`}
            {rushing.touchdowns > 0 && `${rushing.touchdowns}r`}
          </div>
        </div>

        {/* Rushing */}
        <div className="col-span-1 px-1 py-2 text-center">
          {rushing.attempts > 0 ? (
            <div>
              <div className="font-mono font-medium">{rushing.attempts}</div>
              <div className="text-xs text-gray-500">{rushing.yards}y</div>
            </div>
          ) : (
            <div className="text-gray-400">-</div>
          )}
        </div>

        {/* Receiving - Targets/Catches */}
        <div className="col-span-2 px-1 py-2 text-center">
          {receiving.targets > 0 ? (
            <div>
              <div className="font-mono font-medium">
                {receiving.targets}/{receiving.receptions}
              </div>
              <div className="text-xs text-gray-500">
                {receiving.yards}y
              </div>
            </div>
          ) : (
            <div className="text-gray-400">-</div>
          )}
        </div>

        {/* Receiving TDs */}
        <div className="col-span-1 px-1 py-2 text-center">
          <div className="font-mono font-medium">
            {receiving.touchdowns || 0}
          </div>
          <div className="text-xs text-gray-500">rec</div>
        </div>

        {/* Fantasy Points */}
        <div className="col-span-1 px-1 py-2 text-center">
          <div className={`font-mono text-sm ${getFantasyColor()}`}>
            {fantasyPoints ? fantasyPoints.toFixed(1) : '0.0'}
          </div>
          {fantasyPoints >= 15 && <div className="text-xs">🔥</div>}
          {fantasyPoints >= 25 && <div className="text-xs">💎</div>}
        </div>
      </div>
    </div>
  );
};