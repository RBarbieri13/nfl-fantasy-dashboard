import React from "react";

export const PlayerRow = ({ 
  player, 
  showPassing, 
  showRushing, 
  showReceiving 
}) => {
  const { 
    name, 
    passing, 
    rushing, 
    receiving, 
    fantasyPoints,
    opponent,
    isHome,
    gameResult
  } = player;

  // Format player name (first initial + last name for space)
  const formatName = (fullName) => {
    const parts = fullName.split(' ');
    if (parts.length > 1) {
      return `${parts[0][0]}. ${parts[parts.length - 1]}`;
    }
    return fullName;
  };

  // Format opponent display
  const opponentDisplay = opponent ? `${isHome ? 'vs' : '@'}${opponent}` : '-';

  // Get result color
  const getResultColor = () => {
    if (!gameResult) return 'text-gray-500';
    switch (gameResult.result) {
      case 'W': return 'text-green-600';
      case 'L': return 'text-red-600';
      default: return 'text-gray-500';
    }
  };

  return (
    <div className="px-2 py-1.5 hover:bg-black/5 transition-colors">
      <div className="grid grid-cols-12 gap-1 text-xs">
        {/* Player Name & Opponent */}
        <div className="col-span-2">
          <div className="font-medium text-gray-900 truncate" title={name}>
            {formatName(name)}
          </div>
          <div className={`text-xs ${getResultColor()}`}>
            {opponentDisplay}
          </div>
        </div>

        {/* Salary (placeholder) */}
        <div className="col-span-1 text-gray-600">
          $5000
        </div>

        {/* Projection (placeholder) */}
        <div className="col-span-1 text-gray-600">
          {fantasyPoints ? fantasyPoints.toFixed(1) : '0.0'}
        </div>

        {/* Passing Stats */}
        {showPassing && (
          <>
            <div className="col-span-2 font-mono">
              {passing.completions}/{passing.attempts}
            </div>
            <div className="col-span-1 font-mono">
              {passing.yards}
            </div>
            <div className="col-span-1 font-mono">
              {passing.touchdowns}
            </div>
            <div className="col-span-1 font-mono">
              {passing.interceptions}
            </div>
          </>
        )}

        {/* Rushing Stats */}
        {showRushing && (
          <>
            <div className="col-span-1 font-mono">
              {rushing.attempts}
            </div>
            <div className="col-span-1 font-mono">
              {rushing.yards}
            </div>
            <div className="col-span-1 font-mono">
              {rushing.touchdowns}
            </div>
          </>
        )}

        {/* Receiving Stats */}
        {showReceiving && (
          <>
            <div className="col-span-1 font-mono">
              {receiving.targets}
            </div>
            <div className="col-span-1 font-mono">
              {receiving.receptions}
            </div>
            <div className="col-span-1 font-mono">
              {receiving.yards}
            </div>
            <div className="col-span-1 font-mono">
              {receiving.touchdowns}
            </div>
          </>
        )}

        {/* Fantasy Points */}
        <div className="col-span-1 font-mono font-medium">
          <span className={`${fantasyPoints > 15 ? 'text-green-600' : fantasyPoints > 8 ? 'text-yellow-600' : 'text-red-600'}`}>
            {fantasyPoints ? fantasyPoints.toFixed(1) : '0.0'}
          </span>
        </div>
      </div>
    </div>
  );
};