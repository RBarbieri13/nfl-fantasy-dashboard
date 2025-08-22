import React from "react";

export const TimelineControls = ({
  selectedTeam,
  setSelectedTeam,
  centerWeek,
  setCenterWeek,
  selectedSeason,
  setSelectedSeason,
  teams,
  seasons,
  isLoading
}) => {
  return (
    <div className="bg-white rounded-lg shadow-sm border p-6 mb-6">
      <div className="flex flex-wrap items-center gap-6">
        {/* Team Selector */}
        <div className="flex flex-col">
          <label className="text-sm font-medium text-gray-700 mb-1">Team</label>
          <select
            value={selectedTeam}
            onChange={(e) => setSelectedTeam(e.target.value)}
            disabled={isLoading}
            className="w-20 px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white text-sm font-medium"
          >
            {teams.map((team) => (
              <option key={team.abbreviation} value={team.abbreviation}>
                {team.abbreviation}
              </option>
            ))}
          </select>
        </div>

        {/* Week Selector */}
        <div className="flex flex-col">
          <label className="text-sm font-medium text-gray-700 mb-1">Week</label>
          <select
            value={centerWeek}
            onChange={(e) => setCenterWeek(Number(e.target.value))}
            className="w-16 px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white text-sm font-medium"
          >
            {Array.from({ length: 18 }, (_, i) => i + 1).map((week) => (
              <option key={week} value={week}>
                {week}
              </option>
            ))}
          </select>
        </div>

        {/* Pricing Format (placeholder for future use) */}
        <div className="flex flex-col">
          <label className="text-sm font-medium text-gray-700 mb-1">Pricing</label>
          <select
            value="Showdown"
            className="w-24 px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white text-sm font-medium"
            disabled
          >
            <option value="Showdown">Showdown</option>
          </select>
        </div>

        {/* Season Selector */}
        <div className="flex flex-col">
          <label className="text-sm font-medium text-gray-700 mb-1">Season</label>
          <select
            value={selectedSeason}
            onChange={(e) => setSelectedSeason(e.target.value)}
            className="w-40 px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white text-sm"
          >
            {seasons.map((season) => (
              <option key={season.value} value={season.value}>
                {season.label}
              </option>
            ))}
          </select>
        </div>

        {/* Info Display */}
        <div className="flex flex-col text-sm text-gray-600 ml-auto">
          <div>Showing weeks {Math.max(1, centerWeek - 2)} - {Math.min(18, centerWeek + 2)}</div>
          <div className="text-xs text-gray-500">5-week timeline view</div>
        </div>
      </div>
    </div>
  );
};