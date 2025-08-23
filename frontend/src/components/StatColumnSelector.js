import React, { useState, useEffect, useRef } from "react";

export const StatColumnSelector = ({ selectedStats, setSelectedStats }) => {
  const [isOpen, setIsOpen] = useState(false);
  const dropdownRef = useRef(null);

  // Available statistics grouped by category
  const availableStats = {
    "Basic": [
      { id: 'fantasyPoints', label: 'Fantasy Points', abbr: 'FPts' },
      { id: 'opponent', label: 'Opponent', abbr: 'Opp' },
      { id: 'gameResult', label: 'Result', abbr: 'W/L' }
    ],
    "Passing": [
      { id: 'passCompAtt', label: 'Completions/Attempts', abbr: 'C/A' },
      { id: 'passYards', label: 'Passing Yards', abbr: 'PYds' },
      { id: 'passTD', label: 'Passing TDs', abbr: 'PTD' },
      { id: 'passInt', label: 'Interceptions', abbr: 'INT' },
      { id: 'passRating', label: 'Passer Rating', abbr: 'Rate' }
    ],
    "Rushing": [
      { id: 'rushAtt', label: 'Rush Attempts', abbr: 'Att' },
      { id: 'rushYards', label: 'Rushing Yards', abbr: 'RYds' },
      { id: 'rushTD', label: 'Rushing TDs', abbr: 'RTD' },
      { id: 'rushLong', label: 'Longest Rush', abbr: 'Long' }
    ],
    "Receiving": [
      { id: 'recTargets', label: 'Targets', abbr: 'Tgt' },
      { id: 'recCatches', label: 'Receptions', abbr: 'Rec' },
      { id: 'recYards', label: 'Receiving Yards', abbr: 'Yds' },
      { id: 'recTD', label: 'Receiving TDs', abbr: 'TD' },
      { id: 'recLong', label: 'Longest Reception', abbr: 'Long' }
    ],
    "Advanced": [
      { id: 'targetShare', label: 'Target Share', abbr: 'TS%' },
      { id: 'redZone', label: 'Red Zone Usage', abbr: 'RZ' },
      { id: 'snapCount', label: 'Snap Count', abbr: 'Snaps' },
      { id: 'snapPct', label: 'Snap Percentage', abbr: 'Snap%' }
    ]
  };

  // Load saved stats from localStorage on mount
  useEffect(() => {
    const savedStats = localStorage.getItem('fantasy-selected-stats');
    if (savedStats) {
      try {
        const parsed = JSON.parse(savedStats);
        if (Array.isArray(parsed) && parsed.length > 0) {
          setSelectedStats(parsed);
          return;
        }
      } catch (e) {
        console.error('Error parsing saved stats:', e);
      }
    }
    
    // Default stats if none saved
    const defaultStats = ['fantasyPoints', 'passCompAtt', 'rushAtt', 'recTargets', 'recCatches'];
    setSelectedStats(defaultStats);
    localStorage.setItem('fantasy-selected-stats', JSON.stringify(defaultStats));
  }, [setSelectedStats]);

  // Save stats to localStorage whenever they change
  useEffect(() => {
    if (selectedStats.length > 0) {
      localStorage.setItem('fantasy-selected-stats', JSON.stringify(selectedStats));
    }
  }, [selectedStats]);

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setIsOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const toggleStat = (statId) => {
    if (selectedStats.includes(statId)) {
      // Don't allow removing the last stat
      if (selectedStats.length > 1) {
        setSelectedStats(selectedStats.filter(id => id !== statId));
      }
    } else {
      setSelectedStats([...selectedStats, statId]);
    }
  };

  const selectAllInCategory = (category) => {
    const categoryStats = availableStats[category].map(stat => stat.id);
    const newSelected = [...new Set([...selectedStats, ...categoryStats])];
    setSelectedStats(newSelected);
  };

  const clearAllInCategory = (category) => {
    const categoryStats = availableStats[category].map(stat => stat.id);
    const newSelected = selectedStats.filter(id => !categoryStats.includes(id));
    // Ensure at least one stat remains
    if (newSelected.length > 0) {
      setSelectedStats(newSelected);
    }
  };

  const getAllStats = () => {
    const allStats = [];
    Object.values(availableStats).forEach(category => {
      allStats.push(...category);
    });
    return allStats;
  };

  const getSelectedCount = () => selectedStats.length;
  const getTotalCount = () => getAllStats().length;

  return (
    <div className="relative" ref={dropdownRef}>
      {/* Dropdown Trigger */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full px-2 py-1 border border-gray-300 rounded text-sm bg-white hover:bg-gray-50 focus:ring-1 focus:ring-blue-500 focus:border-blue-500 transition-colors flex items-center justify-between"
      >
        <span className="truncate">
          {getSelectedCount()} of {getTotalCount()} stats
        </span>
        <svg 
          className={`w-3 h-3 transition-transform duration-200 ${isOpen ? 'rotate-180' : ''}`}
          fill="none" 
          viewBox="0 0 24 24" 
          stroke="currentColor"
        >
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
        </svg>
      </button>

      {/* Dropdown Content */}
      {isOpen && (
        <div className="absolute top-full left-0 right-0 mt-1 bg-white border border-gray-300 rounded-lg shadow-lg z-50 max-h-96 overflow-y-auto">
          <div className="p-2">
            {/* Header */}
            <div className="flex items-center justify-between mb-2 pb-2 border-b border-gray-200">
              <h4 className="text-xs font-semibold text-gray-700 uppercase">Statistics</h4>
              <div className="text-xs text-gray-500">
                {getSelectedCount()} selected
              </div>
            </div>

            {/* Categories */}
            {Object.entries(availableStats).map(([category, stats]) => (
              <div key={category} className="mb-3">
                {/* Category Header */}
                <div className="flex items-center justify-between mb-1">
                  <h5 className="text-xs font-medium text-gray-600">{category}</h5>
                  <div className="flex space-x-1">
                    <button
                      onClick={() => selectAllInCategory(category)}
                      className="text-xs text-blue-600 hover:text-blue-800"
                    >
                      All
                    </button>
                    <span className="text-xs text-gray-400">|</span>
                    <button
                      onClick={() => clearAllInCategory(category)}
                      className="text-xs text-red-600 hover:text-red-800"
                    >
                      None
                    </button>
                  </div>
                </div>

                {/* Stats in Category */}
                <div className="space-y-1">
                  {stats.map(stat => {
                    const isSelected = selectedStats.includes(stat.id);
                    const isLastSelected = selectedStats.length === 1 && isSelected;
                    
                    return (
                      <label
                        key={stat.id}
                        className={`
                          flex items-center text-xs cursor-pointer p-1 rounded hover:bg-gray-50
                          ${isLastSelected ? 'opacity-50 cursor-not-allowed' : ''}
                        `}
                      >
                        <input
                          type="checkbox"
                          checked={isSelected}
                          onChange={() => toggleStat(stat.id)}
                          disabled={isLastSelected}
                          className="mr-2 w-3 h-3 text-blue-600 rounded focus:ring-blue-500 focus:ring-1"
                        />
                        <div className="flex-1 min-w-0">
                          <div className="font-medium text-gray-800 truncate">
                            {stat.label}
                          </div>
                          <div className="text-gray-500 truncate">
                            {stat.abbr}
                          </div>
                        </div>
                      </label>
                    );
                  })}
                </div>
              </div>
            ))}

            {/* Footer */}
            <div className="pt-2 border-t border-gray-200">
              <div className="flex items-center justify-between">
                <button
                  onClick={() => {
                    const allStatIds = getAllStats().map(stat => stat.id);
                    setSelectedStats(allStatIds);
                  }}
                  className="text-xs text-blue-600 hover:text-blue-800 font-medium"
                >
                  Select All
                </button>
                <button
                  onClick={() => setIsOpen(false)}
                  className="text-xs bg-gray-100 hover:bg-gray-200 px-2 py-1 rounded transition-colors"
                >
                  Done
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};