import React from "react";
import { PlayerRow } from "./PlayerRow";

export const PositionGroup = ({ 
  position, 
  players, 
  showPassing, 
  showRushing, 
  showReceiving 
}) => {
  if (!players || players.length === 0) return null;

  const positionColors = {
    QB: "bg-purple-50 border-purple-200",
    RB: "bg-green-50 border-green-200", 
    WR: "bg-blue-50 border-blue-200",
    TE: "bg-orange-50 border-orange-200"
  };

  const positionTextColors = {
    QB: "text-purple-700",
    RB: "text-green-700",
    WR: "text-blue-700", 
    TE: "text-orange-700"
  };

  return (
    <div className={`border rounded-lg ${positionColors[position] || 'bg-gray-50 border-gray-200'}`}>
      {/* Position Header */}
      <div className="px-3 py-2 border-b border-current/20">
        <h4 className={`text-sm font-bold ${positionTextColors[position] || 'text-gray-700'}`}>
          {position}
        </h4>
      </div>

      {/* Stat Headers */}
      <div className="px-2 py-1 bg-black/5 border-b border-current/10">
        <div className="grid grid-cols-12 gap-1 text-xs font-medium text-gray-700">
          <div className="col-span-2">Player</div>
          <div className="col-span-1">$</div>
          <div className="col-span-1">Proj</div>
          
          {showPassing && (
            <>
              <div className="col-span-2">Cmp/Att</div>
              <div className="col-span-1">Yds</div>
              <div className="col-span-1">TD</div>
              <div className="col-span-1">INT</div>
            </>
          )}
          
          {showRushing && (
            <>
              <div className="col-span-1">Att</div>
              <div className="col-span-1">Yds</div>
              <div className="col-span-1">TD</div>
            </>
          )}
          
          {showReceiving && (
            <>
              <div className="col-span-1">Tgs</div>
              <div className="col-span-1">Rec</div>
              <div className="col-span-1">Yds</div>
              <div className="col-span-1">TD</div>
            </>
          )}
          
          <div className="col-span-1">FPts</div>
        </div>
      </div>

      {/* Player Rows */}
      <div className="divide-y divide-current/10">
        {players.map((player, index) => (
          <PlayerRow
            key={player.id || index}
            player={player}
            showPassing={showPassing}
            showRushing={showRushing}
            showReceiving={showReceiving}
          />
        ))}
      </div>
    </div>
  );
};