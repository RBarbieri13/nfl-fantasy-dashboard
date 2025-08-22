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
    <div className="bg-white rounded-lg shadow-lg border border-gray-200 mb-6 overflow-hidden">
      {/* Header */}
      <div className="bg-gradient-to-r from-gray-700 to-gray-800 px-6 py-3">
        <h3 className="text-white font-semibold">Timeline Controls</h3>
        <p className="text-gray-300 text-sm">Configure your analysis parameters</p>
      </div>
      
      {/* Controls Grid */}
      <div className="p-6">
        <div className="grid grid-cols-2 md:grid-cols-4 xl:grid-cols-6 gap-6">
          {/* Team Selector */}
          <div className="space-y-2">
            <label className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Team</label>
            <select
              value={selectedTeam}
              onChange={(e) => setSelectedTeam(e.target.value)}
              disabled={isLoading}
              className="w-full px-3 py-2 border-2 border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white text-sm font-bold text-center transition-all duration-200 hover:border-gray-400"
            >
              {teams.map((team) => (
                <option key={team.abbreviation} value={team.abbreviation}>
                  {team.abbreviation}
                </option>
              ))}
            </select>
            <p className="text-xs text-gray-500">NFL Team</p>
          </div>

          {/* Week Selector */}
          <div className="space-y-2">
            <label className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Week</label>
            <select
              value={centerWeek}
              onChange={(e) => setCenterWeek(Number(e.target.value))}
              className="w-full px-3 py-2 border-2 border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white text-sm font-bold text-center transition-all duration-200 hover:border-gray-400"
            >
              {Array.from({ length: 18 }, (_, i) => i + 1).map((week) => (
                <option key={week} value={week}>
                  {week}
                </option>
              ))}
            </select>
            <p className="text-xs text-gray-500">Center Week</p>
          </div>

          {/* Pricing Format */}
          <div className="space-y-2">
            <label className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Format</label>
            <select
              value="Showdown"
              className="w-full px-3 py-2 border-2 border-gray-300 rounded-lg bg-gray-100 text-sm font-bold text-center cursor-not-allowed"
              disabled
            >
              <option value="Showdown">Showdown</option>
            </select>
            <p className="text-xs text-gray-500">DFS Format</p>
          </div>

          {/* Season Selector */}
          <div className="space-y-2">
            <label className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Season</label>
            <select
              value={selectedSeason}
              onChange={(e) => setSelectedSeason(e.target.value)}
              className="w-full px-3 py-2 border-2 border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white text-sm transition-all duration-200 hover:border-gray-400"
            >
              {seasons.map((season) => (
                <option key={season.value} value={season.value}>
                  {season.label.replace(' Regular Season', '')}
                </option>
              ))}
            </select>
            <p className="text-xs text-gray-500">NFL Season</p>
          </div>

          {/* Week Range Display */}
          <div className="space-y-2">
            <label className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Range</label>
            <div className="px-3 py-2 bg-blue-50 border-2 border-blue-200 rounded-lg text-center">
              <div className="text-sm font-bold text-blue-800">
                {Math.max(1, centerWeek - 2)} - {Math.min(18, centerWeek + 2)}
              </div>
            </div>
            <p className="text-xs text-gray-500">Week Span</p>
          </div>

          {/* Data Stats */}
          <div className="space-y-2">
            <label className="text-sm font-semibold text-gray-700 uppercase tracking-wide">View</label>
            <div className="px-3 py-2 bg-green-50 border-2 border-green-200 rounded-lg text-center">
              <div className="text-sm font-bold text-green-800">5-Week</div>
            </div>
            <p className="text-xs text-gray-500">Timeline</p>
          </div>
        </div>

        {/* Additional Info Bar */}
        <div className="mt-6 pt-4 border-t border-gray-200">
          <div className="flex items-center justify-between text-sm">
            <div className="flex items-center space-x-6">
              <div className="flex items-center">
                <div className="w-3 h-3 bg-purple-400 rounded-full mr-2"></div>
                <span className="text-gray-600">QB</span>
              </div>
              <div className="flex items-center">
                <div className="w-3 h-3 bg-green-400 rounded-full mr-2"></div>
                <span className="text-gray-600">RB</span>
              </div>
              <div className="flex items-center">
                <div className="w-3 h-3 bg-blue-400 rounded-full mr-2"></div>
                <span className="text-gray-600">WR</span>
              </div>
              <div className="flex items-center">
                <div className="w-3 h-3 bg-orange-400 rounded-full mr-2"></div>
                <span className="text-gray-600">TE</span>
              </div>
            </div>
            <div className="text-gray-500">
              <span className="font-medium">Data Format:</span> Box Score • PPR Scoring • Game Results
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};