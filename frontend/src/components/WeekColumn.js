import React from "react";
import { GridPlayerRow } from "./GridPlayerRow";

export const WeekColumn = ({ week, data, isCenter, isFirst, isLast }) => {
  const { players, error } = data || {};

  // Combine all players into a single array with position info
  const allPlayers = [];
  if (players) {
    ['QB', 'RB', 'WR', 'TE'].forEach(position => {
      if (players[position]) {
        players[position].forEach(player => {
          allPlayers.push({ ...player, position });
        });
      }
    });
  }

  const columnClass = `
    flex-none w-80 border-r border-gray-100 bg-white
    ${isCenter ? 'bg-blue-50 border-blue-200 shadow-md' : ''}
    ${isLast ? 'border-r-0' : ''}
  `;

  return (
    <div className={columnClass}>
      {/* Week Header - Enhanced */}
      <div className={`
        px-4 py-3 border-b-2 border-gray-200 
        ${isCenter ? 'bg-gradient-to-r from-blue-500 to-blue-600 text-white' : 'bg-gray-50'}
      `}>
        <div className="flex items-center justify-between">
          <div>
            <h3 className={`text-lg font-bold ${isCenter ? 'text-white' : 'text-gray-900'}`}>
              Week {week}
            </h3>
            {isCenter && <div className="text-xs text-blue-100">FOCUS WEEK</div>}
          </div>
          <div className={`text-right text-xs ${isCenter ? 'text-blue-100' : 'text-gray-500'}`}>
            <div>{allPlayers.length} Players</div>
          </div>
        </div>
        {error && (
          <div className="text-xs text-red-500 mt-1 bg-red-50 px-2 py-1 rounded">
            Data unavailable
          </div>
        )}
      </div>

      {/* Grid Headers */}
      <div className="bg-gray-800 text-white text-xs font-medium">
        <div className="grid grid-cols-12 gap-px bg-gray-600">
          <div className="col-span-2 px-2 py-2 bg-gray-800">Player</div>
          <div className="col-span-1 px-1 py-2 bg-gray-800 text-center">Pos</div>
          <div className="col-span-1 px-1 py-2 bg-gray-800 text-center">Opp</div>
          <div className="col-span-2 px-1 py-2 bg-gray-800 text-center">Pass C/A</div>
          <div className="col-span-1 px-1 py-2 bg-gray-800 text-center">PyTD</div>
          <div className="col-span-1 px-1 py-2 bg-gray-800 text-center">Rush</div>
          <div className="col-span-2 px-1 py-2 bg-gray-800 text-center">Rec T/C</div>
          <div className="col-span-1 px-1 py-2 bg-gray-800 text-center">RyTD</div>
          <div className="col-span-1 px-1 py-2 bg-gray-800 text-center">FPts</div>
        </div>
      </div>

      {/* Player Grid */}
      <div className="divide-y divide-gray-100">
        {allPlayers.length > 0 ? (
          allPlayers.map((player, index) => (
            <GridPlayerRow
              key={player.id || `${player.position}-${index}`}
              player={player}
              isEven={index % 2 === 0}
              isCenter={isCenter}
            />
          ))
        ) : (
          <div className="px-4 py-8 text-center text-gray-500 text-sm">
            <div className="text-gray-400 mb-2">📊</div>
            No player data available
          </div>
        )}
      </div>

      {/* Week Summary Footer */}
      {allPlayers.length > 0 && (
        <div className="border-t-2 border-gray-200 bg-gray-50 px-3 py-2">
          <div className="flex justify-between text-xs text-gray-600">
            <div>
              <span className="font-medium">Total FPts:</span> 
              <span className="ml-1 font-bold text-gray-800">
                {allPlayers.reduce((sum, p) => sum + (p.fantasyPoints || 0), 0).toFixed(1)}
              </span>
            </div>
            <div>
              <span className="font-medium">Avg:</span>
              <span className="ml-1 font-bold text-gray-800">
                {(allPlayers.reduce((sum, p) => sum + (p.fantasyPoints || 0), 0) / allPlayers.length).toFixed(1)}
              </span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};