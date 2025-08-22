import React from "react";
import { PositionGroup } from "./PositionGroup";

export const WeekColumn = ({ week, data, isCenter }) => {
  const { players, error } = data || {};

  const columnClass = `
    flex-shrink-0 w-80 border-r border-gray-200 last:border-r-0
    ${isCenter ? 'bg-blue-50 border-blue-200' : 'bg-white'}
  `;

  return (
    <div className={columnClass}>
      {/* Week Header */}
      <div className={`px-4 py-3 border-b ${isCenter ? 'bg-blue-100 border-blue-200' : 'bg-gray-50 border-gray-200'}`}>
        <h3 className="text-lg font-bold text-gray-900">Week {week}</h3>
        {error && (
          <p className="text-xs text-red-600 mt-1">Data unavailable</p>
        )}
      </div>

      {/* Position Groups */}
      <div className="p-3 space-y-4">
        {players ? (
          <>
            {/* Quarterbacks */}
            {players.QB?.length > 0 && (
              <PositionGroup
                position="QB"
                players={players.QB}
                showPassing={true}
                showRushing={true}
                showReceiving={false}
              />
            )}

            {/* Running Backs */}
            {players.RB?.length > 0 && (
              <PositionGroup
                position="RB"
                players={players.RB}
                showPassing={false}
                showRushing={true}
                showReceiving={true}
              />
            )}

            {/* Wide Receivers */}
            {players.WR?.length > 0 && (
              <PositionGroup
                position="WR"
                players={players.WR}
                showPassing={false}
                showRushing={false}
                showReceiving={true}
              />
            )}

            {/* Tight Ends */}
            {players.TE?.length > 0 && (
              <PositionGroup
                position="TE"
                players={players.TE}
                showPassing={false}
                showRushing={false}
                showReceiving={true}
              />
            )}
          </>
        ) : (
          <div className="text-center py-8 text-gray-500 text-sm">
            No data available
          </div>
        )}
      </div>
    </div>
  );
};