import React, { useState, useEffect } from "react";
import { StatColumnSelector } from "./StatColumnSelector";

export const TimelineControls = ({
  selectedTeam,
  setSelectedTeam,
  selectedWeeks,
  setSelectedWeeks,
  selectedSeason,
  setSelectedSeason,
  teams,
  seasons,
  isLoading,
  selectedStats,
  setSelectedStats
}) => {
  const [isExpanded, setIsExpanded] = useState(false);
  const [weekRangeMode, setWeekRangeMode] = useState('preset');
  const [startWeek, setStartWeek] = useState(14);
  const [endWeek, setEndWeek] = useState(18);

  // Load expanded state from localStorage
  useEffect(() => {
    const savedExpanded = localStorage.getItem('timeline-controls-expanded');
    if (savedExpanded !== null) {
      setIsExpanded(JSON.parse(savedExpanded));
    }
  }, []);

  // Save expanded state to localStorage
  const toggleExpanded = () => {
    const newExpanded = !isExpanded;
    setIsExpanded(newExpanded);
    localStorage.setItem('timeline-controls-expanded', JSON.stringify(newExpanded));
  };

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
      setSelectedWeeks([...selectedWeeks, week].sort((a, b) => a - b));
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-lg border border-gray-200 mb-4 overflow-hidden">
      {/* Compact Header */}
      <div 
        className="bg-gradient-to-r from-gray-700 to-gray-800 px-4 py-2 cursor-pointer hover:from-gray-600 hover:to-gray-700 transition-colors"
        onClick={toggleExpanded}
      >
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <h3 className="text-white font-semibold text-sm">Controls</h3>
            <div className="flex items-center space-x-3 text-xs text-gray-300">
              <span>{selectedTeam}</span>
              <span>•</span>
              <span>{selectedWeeks.length}W</span>
              <span>•</span>
              <span>{selectedStats.length} Stats</span>
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <span className="text-xs text-gray-300">
              {isExpanded ? 'Collapse' : 'Expand'} 
            </span>
            <svg 
              className={`w-4 h-4 text-white transition-transform duration-200 ${isExpanded ? 'rotate-180' : ''}`}
              fill="none" 
              viewBox="0 0 24 24" 
              stroke="currentColor"
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
            </svg>
          </div>
        </div>
      </div>

      {/* Expandable Content */}
      {isExpanded && (
        <div className="p-4 space-y-4">
          {/* Primary Controls - Compact Row */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            {/* Team Selector */}
            <div className="space-y-1">
              <label className="text-xs font-semibold text-gray-700 uppercase tracking-wide">Team</label>
              <select
                value={selectedTeam}
                onChange={(e) => setSelectedTeam(e.target.value)}
                disabled={isLoading}
                className="w-full px-2 py-1 border border-gray-300 rounded text-sm focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
              >
                {teams.map((team) => (
                  <option key={team.abbreviation} value={team.abbreviation}>
                    {team.abbreviation}
                  </option>
                ))}
              </select>
            </div>

            {/* Season Selector */}
            <div className="space-y-1">
              <label className="text-xs font-semibold text-gray-700 uppercase tracking-wide">Season</label>
              <select
                value={selectedSeason}
                onChange={(e) => setSelectedSeason(e.target.value)}
                className="w-full px-2 py-1 border border-gray-300 rounded text-sm focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
              >
                {Array.isArray(seasons) && seasons.map((season, idx) => {
                  const value = (season && (season.value ?? season)) ?? `season-${idx}`;
                  const rawLabel = season && season.label ? season.label : String(season && season.value ? season.value : season || "");
                  const label = rawLabel ? String(rawLabel).replace(' Regular Season', '') : String(value);
                  return (
                    <option key={value} value={value}>
                      {label}
                    </option>
                  );
                })}
              </select>
            </div>

            {/* Week Range Mode */}
            <div className="space-y-1">
              <label className="text-xs font-semibold text-gray-700 uppercase tracking-wide">Week Selection</label>
              <select
                value={weekRangeMode}
                onChange={(e) => setWeekRangeMode(e.target.value)}
                className="w-full px-2 py-1 border border-gray-300 rounded text-sm focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
              >
                <option value="preset">Preset Ranges</option>
                <option value="custom">Custom Range</option>
              </select>
            </div>

            {/* Stats Column Selector */}
            <div className="space-y-1">
              <label className="text-xs font-semibold text-gray-700 uppercase tracking-wide">Stats Columns</label>
              <StatColumnSelector 
                selectedStats={selectedStats}
                setSelectedStats={setSelectedStats}
              />
            </div>
          </div>

          {/* Week Range Controls */}
          {weekRangeMode === 'preset' ? (
            <div className="space-y-2">
              <h4 className="text-xs font-semibold text-gray-700 uppercase tracking-wide">Preset Ranges</h4>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
                <button
                  onClick={() => handlePresetRange('recent5')}
                  className="px-3 py-1 bg-blue-100 hover:bg-blue-200 text-blue-800 rounded text-xs font-medium transition-colors"
                >
                  Recent 5
                </button>
                <button
                  onClick={() => handlePresetRange('playoffs')}
                  className="px-3 py-1 bg-green-100 hover:bg-green-200 text-green-800 rounded text-xs font-medium transition-colors"
                >
                  Playoffs
                </button>
                <button
                  onClick={() => handlePresetRange('midseason')}
                  className="px-3 py-1 bg-orange-100 hover:bg-orange-200 text-orange-800 rounded text-xs font-medium transition-colors"
                >
                  Mid Season
                </button>
                <button
                  onClick={() => handlePresetRange('full')}
                  className="px-3 py-1 bg-purple-100 hover:bg-purple-200 text-purple-800 rounded text-xs font-medium transition-colors"
                >
                  Full Season
                </button>
              </div>
            </div>
          ) : (
            <div className="space-y-2">
              <h4 className="text-xs font-semibold text-gray-700 uppercase tracking-wide">Custom Range</h4>
              <div className="flex items-center space-x-3">
                <select
                  value={startWeek}
                  onChange={(e) => setStartWeek(Number(e.target.value))}
                  className="px-2 py-1 border border-gray-300 rounded text-xs"
                >
                  {Array.from({ length: 18 }, (_, i) => i + 1).map(week => (
                    <option key={week} value={week}>Week {week}</option>
                  ))}
                </select>
                <span className="text-xs text-gray-500">to</span>
                <select
                  value={endWeek}
                  onChange={(e) => setEndWeek(Number(e.target.value))}
                  className="px-2 py-1 border border-gray-300 rounded text-xs"
                >
                  {Array.from({ length: 18 }, (_, i) => i + 1).map(week => (
                    <option key={week} value={week}>Week {week}</option>
                  ))}
                </select>
                <button
                  onClick={handleCustomRange}
                  className="px-3 py-1 bg-blue-600 hover:bg-blue-700 text-white rounded text-xs font-medium transition-colors"
                >
                  Apply
                </button>
              </div>
            </div>
          )}

          {/* Individual Week Toggles - Compact Grid */}
          <div className="space-y-2">
            <h4 className="text-xs font-semibold text-gray-700 uppercase tracking-wide">Week Toggle</h4>
            <div className="grid grid-cols-6 md:grid-cols-9 lg:grid-cols-18 gap-1">
              {Array.from({ length: 18 }, (_, i) => i + 1).map(week => {
                const matchup = getWeekMatchups(week);
                const isSelected = selectedWeeks.includes(week);
                
                return (
                  <div
                    key={week}
                    onClick={() => toggleWeek(week)}
                    className={`
                      p-1 rounded border cursor-pointer transition-all duration-150 text-center
                      ${isSelected 
                        ? 'border-blue-500 bg-blue-100 text-blue-800' 
                        : 'border-gray-300 bg-white text-gray-600 hover:border-gray-400 hover:bg-gray-50'
                      }
                    `}
                  >
                    <div className="text-xs font-bold">W{week}</div>
                    {isSelected && (
                      <div className="text-xs truncate" title={matchup.opponent}>
                        {matchup.opponent.substring(0, 5)}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>

          {/* Legend - Compact */}
          <div className="pt-2 border-t border-gray-200">
            <div className="flex items-center justify-between text-xs">
              <div className="flex items-center space-x-3">
                <div className="flex items-center">
                  <div className="w-2 h-2 bg-purple-400 rounded-full mr-1"></div>
                  <span className="text-gray-600">QB</span>
                </div>
                <div className="flex items-center">
                  <div className="w-2 h-2 bg-green-400 rounded-full mr-1"></div>
                  <span className="text-gray-600">RB</span>
                </div>
                <div className="flex items-center">
                  <div className="w-2 h-2 bg-blue-400 rounded-full mr-1"></div>
                  <span className="text-gray-600">WR</span>
                </div>
                <div className="flex items-center">
                  <div className="w-2 h-2 bg-orange-400 rounded-full mr-1"></div>
                  <span className="text-gray-600">TE</span>
                </div>
              </div>
              <div className="text-gray-500">
                {selectedWeeks.length} weeks • {selectedStats.length} stats • Frozen columns
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};