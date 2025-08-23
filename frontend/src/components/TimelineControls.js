import React, { useState } from "react";

export const TimelineControls = ({
  selectedTeam,
  setSelectedTeam,
  selectedWeeks,
  setSelectedWeeks,
  selectedSeason,
  setSelectedSeason,
  teams,
  seasons,
  isLoading
}) => {
  const [weekRangeMode, setWeekRangeMode] = useState('preset'); // 'preset' or 'custom'
  const [startWeek, setStartWeek] = useState(14);
  const [endWeek, setEndWeek] = useState(18);

  // Mock matchup data - in real app, this would come from API
  const getWeekMatchups = (week) => {
    const matchups = {
      13: { opponent: 'vs LAC', time: 'Sun 1:00 PM', total: 47.5 },
      14: { opponent: '@ MIN', time: 'Sun 1:00 PM', total: 44.5 },
      15: { opponent: 'vs LV', time: 'Mon 8:15 PM', total: 43.5 },
      16: { opponent: '@ WAS', time: 'Sun 8:20 PM', total: 46.5 },
      17: { opponent: 'vs NYG', time: 'Sun 1:00 PM', total: 45.0 },
      18: { opponent: '@ TB', time: 'Sun 1:00 PM', total: 48.0 }
    };
    return matchups[week] || { opponent: 'TBD', time: 'TBD', total: 0 };
  };

  const handlePresetRange = (preset) => {
    switch (preset) {
      case 'recent5':
        setSelectedWeeks([14, 15, 16, 17, 18]);
        break;
      case 'playoffs':
        setSelectedWeeks([15, 16, 17, 18]);
        break;
      case 'midseason':
        setSelectedWeeks([9, 10, 11, 12, 13]);
        break;
      case 'full':
        setSelectedWeeks(Array.from({ length: 18 }, (_, i) => i + 1));
        break;
      default:
        break;
    }
  };

  const handleCustomRange = () => {
    const weeks = [];
    for (let i = startWeek; i <= endWeek; i++) {
      weeks.push(i);
    }
    setSelectedWeeks(weeks);
  };

  const toggleWeek = (week) => {
    if (selectedWeeks.includes(week)) {
      setSelectedWeeks(selectedWeeks.filter(w => w !== week));
    } else {
      setSelectedWeeks([...selectedWeeks].sort((a, b) => a - b));
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-lg border border-gray-200 mb-6 overflow-hidden">
      {/* Header */}
      <div className="bg-gradient-to-r from-gray-700 to-gray-800 px-6 py-3">
        <h3 className="text-white font-semibold">Advanced Timeline Controls</h3>
        <p className="text-gray-300 text-sm">Configure team, weeks, and view options</p>
      </div>
      
      {/* Main Controls */}
      <div className="p-6">
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-6 mb-6">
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
                  {team.abbreviation} - {team.city} {team.name}
                </option>
              ))}
            </select>
            <p className="text-xs text-gray-500">NFL Team</p>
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

          {/* Week Range Mode */}
          <div className="space-y-2">
            <label className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Week Selection</label>
            <select
              value={weekRangeMode}
              onChange={(e) => setWeekRangeMode(e.target.value)}
              className="w-full px-3 py-2 border-2 border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white text-sm transition-all duration-200 hover:border-gray-400"
            >
              <option value="preset">Preset Ranges</option>
              <option value="custom">Custom Range</option>
            </select>
            <p className="text-xs text-gray-500">Selection Mode</p>
          </div>

          {/* Active Weeks Display */}
          <div className="space-y-2">
            <label className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Active Weeks</label>
            <div className="px-3 py-2 bg-blue-50 border-2 border-blue-200 rounded-lg text-center">
              <div className="text-sm font-bold text-blue-800">
                {selectedWeeks.length > 0 ? `${Math.min(...selectedWeeks)}-${Math.max(...selectedWeeks)}` : 'None'}
              </div>
            </div>
            <p className="text-xs text-gray-500">{selectedWeeks.length} Weeks</p>
          </div>
        </div>

        {/* Week Range Controls */}
        {weekRangeMode === 'preset' ? (
          <div className="space-y-3">
            <h4 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Preset Week Ranges</h4>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              <button
                onClick={() => handlePresetRange('recent5')}
                className="px-4 py-2 bg-blue-100 hover:bg-blue-200 text-blue-800 rounded-lg text-sm font-medium transition-colors"
              >
                Recent 5 (14-18)
              </button>
              <button
                onClick={() => handlePresetRange('playoffs')}
                className="px-4 py-2 bg-green-100 hover:bg-green-200 text-green-800 rounded-lg text-sm font-medium transition-colors"
              >
                Playoffs (15-18)
              </button>
              <button
                onClick={() => handlePresetRange('midseason')}
                className="px-4 py-2 bg-orange-100 hover:bg-orange-200 text-orange-800 rounded-lg text-sm font-medium transition-colors"
              >
                Mid Season (9-13)
              </button>
              <button
                onClick={() => handlePresetRange('full')}
                className="px-4 py-2 bg-purple-100 hover:bg-purple-200 text-purple-800 rounded-lg text-sm font-medium transition-colors"
              >
                Full Season (1-18)
              </button>
            </div>
          </div>
        ) : (
          <div className="space-y-3">
            <h4 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Custom Week Range</h4>
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                <label className="text-sm text-gray-600">From Week:</label>
                <select
                  value={startWeek}
                  onChange={(e) => setStartWeek(Number(e.target.value))}
                  className="px-2 py-1 border border-gray-300 rounded text-sm"
                >
                  {Array.from({ length: 18 }, (_, i) => i + 1).map(week => (
                    <option key={week} value={week}>Week {week}</option>
                  ))}
                </select>
              </div>
              <div className="flex items-center space-x-2">
                <label className="text-sm text-gray-600">To Week:</label>
                <select
                  value={endWeek}
                  onChange={(e) => setEndWeek(Number(e.target.value))}
                  className="px-2 py-1 border border-gray-300 rounded text-sm"
                >
                  {Array.from({ length: 18 }, (_, i) => i + 1).map(week => (
                    <option key={week} value={week}>Week {week}</option>
                  ))}
                </select>
              </div>
              <button
                onClick={handleCustomRange}
                className="px-4 py-1 bg-blue-600 hover:bg-blue-700 text-white rounded text-sm font-medium transition-colors"
              >
                Apply Range
              </button>
            </div>
          </div>
        )}

        {/* Individual Week Controls with Matchups */}
        <div className="mt-6">
          <h4 className="text-sm font-semibold text-gray-700 uppercase tracking-wide mb-3">Week Details & Toggle</h4>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-3">
            {Array.from({ length: 18 }, (_, i) => i + 1).map(week => {
              const matchup = getWeekMatchups(week);
              const isSelected = selectedWeeks.includes(week);
              
              return (
                <div
                  key={week}
                  onClick={() => toggleWeek(week)}
                  className={`
                    p-3 rounded-lg border-2 cursor-pointer transition-all duration-200
                    ${isSelected 
                      ? 'border-blue-500 bg-blue-50 shadow-sm' 
                      : 'border-gray-200 bg-white hover:border-gray-300 hover:bg-gray-50'
                    }
                  `}
                >
                  <div className="text-center">
                    <div className={`text-sm font-bold ${isSelected ? 'text-blue-800' : 'text-gray-900'}`}>
                      Week {week}
                    </div>
                    <div className={`text-xs ${isSelected ? 'text-blue-600' : 'text-gray-600'}`}>
                      {matchup.opponent}
                    </div>
                    <div className={`text-xs ${isSelected ? 'text-blue-500' : 'text-gray-500'}`}>
                      {matchup.time}
                    </div>
                    {matchup.total > 0 && (
                      <div className={`text-xs ${isSelected ? 'text-blue-500' : 'text-gray-500'}`}>
                        O/U {matchup.total}
                      </div>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Data Format Info */}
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
              <span className="font-medium">Format:</span> Player Rows • Week Columns • Responsive Density
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};