import { useState, useEffect, useMemo, useCallback, useRef } from 'react'
import { AgGridReact } from 'ag-grid-react'
import { ColDef, GridApi, GridReadyEvent, ValueFormatterParams, CellClassParams } from 'ag-grid-community'
import { useQuery } from '@tanstack/react-query'
import axios from 'axios'
import './App.css'

// Types
interface PlayerStats {
  player_id: string
  player_name: string
  player_display_name: string
  position: string
  team: string
  season: number
  week_start?: number
  week_end?: number
  week?: number
  completions?: number
  attempts?: number
  passing_yards?: number
  passing_tds?: number
  interceptions?: number
  sacks?: number
  rushing_yards?: number
  rushing_tds?: number
  rushing_attempts?: number
  receptions?: number
  targets?: number
  receiving_yards?: number
  receiving_tds?: number
  fantasy_points_standard?: number
  fantasy_points_half_ppr?: number
  fantasy_points_ppr?: number
  passing_air_yards?: number
  passing_yards_after_catch?: number
  passing_first_downs?: number
  rushing_first_downs?: number
  receiving_first_downs?: number
  target_share?: number
  air_yards_share?: number
  racr?: number
  wopr?: number
  special_teams_tds?: number
  // DFS Salary
  dk_salary?: number
  // Snap count fields
  total_offense_snaps?: number
  total_defense_snaps?: number
  total_st_snaps?: number
  avg_offense_pct?: number
  avg_defense_pct?: number
  avg_st_pct?: number
  games_played?: number
}

interface Metadata {
  seasons: number[]
  weeks: number[]
  teams: string[]
  positions: string[]
  total_records: number
  last_updated: string
}

interface UpcomingGame {
  game_id: string
  week: number
  home_team: string
  away_team: string
  game_time: string
  spread: string
  total: string
  home_score?: number
  away_score?: number
  status: string
}

// API functions
const fetchPlayerStatsRange = async (season: number, weekRange: {min: number, max: number}, team?: string, position?: string) => {
  const params = new URLSearchParams()
  params.append('season', season.toString())
  params.append('week_start', weekRange.min.toString())
  params.append('week_end', weekRange.max.toString())
  if (team) params.append('team', team)
  if (position) params.append('position', position)
  params.append('limit', '10000')
  
  const response = await axios.get(`/api/player-stats-with-snaps?${params}`)
  return response.data as PlayerStats[]
}

const fetchMetadata = async () => {
  const response = await axios.get('/api/metadata')
  return response.data as Metadata
}

const fetchUpcomingGames = async (week: number = 3) => {
  const response = await axios.get(`/api/upcoming-games?week=${week}`)
  return response.data as UpcomingGame[]
}

function App() {
  const gridRef = useRef<AgGridReact>(null)
  const [gridApi, setGridApi] = useState<GridApi | null>(null)
  const [selectedSeason, setSelectedSeason] = useState(2024)
  const [weekRange, setWeekRange] = useState<{min: number, max: number}>({min: 1, max: 22})
  const [selectedTeam, setSelectedTeam] = useState<string | undefined>(undefined)
  const [selectedPosition, setSelectedPosition] = useState<string | undefined>(undefined)
  const [quickFilter, setQuickFilter] = useState('')

  // Fetch metadata
  const { data: metadata } = useQuery({
    queryKey: ['metadata'],
    queryFn: fetchMetadata,
    staleTime: 5 * 60 * 1000
  })

  // Fetch player stats
  const { data: playerStats, isLoading } = useQuery({
    queryKey: ['playerStats', selectedSeason, weekRange, selectedTeam, selectedPosition],
    queryFn: () => fetchPlayerStatsRange(selectedSeason, weekRange, selectedTeam, selectedPosition),
    enabled: !!metadata,
    staleTime: 30 * 1000
  })

  // Fetch upcoming games
  const { data: upcomingGames } = useQuery({
    queryKey: ['upcomingGames', 3],
    queryFn: () => fetchUpcomingGames(3),
    staleTime: 10 * 60 * 1000
  })

  // Column definitions
  const columnDefs: ColDef[] = useMemo(() => [
    // Basic Info - Pinned Left
    {
      headerName: 'Player',
      field: 'player_display_name',
      width: 160,
      pinned: 'left',
      cellClass: 'player-name-cell',
      floatingFilter: true,
      headerTooltip: 'Player Name',
      cellStyle: { 
        color: '#000000',
        fontWeight: '500'
      }
    },
    {
      headerName: 'Pos',
      field: 'position',
      width: 50,
      pinned: 'left',
      cellClass: (params: CellClassParams) => {
        const pos = params.value as string
        return `position-${pos?.toLowerCase()}`
      },
      floatingFilter: true,
      headerTooltip: 'Position - QB, RB, WR, TE',
      headerClass: 'narrow-header',
    },
    {
      headerName: 'Team',
      field: 'team',
      width: 55,
      pinned: 'left',
      floatingFilter: true,
      headerTooltip: 'Team Abbreviation',
      headerClass: 'narrow-header',
    },
    {
      headerName: 'Wks',
      field: 'week_range',
      width: 55,
      pinned: 'left',
      floatingFilter: true,
      headerTooltip: 'Week Range',
      valueGetter: (params: any) => {
        if (params.data.week_start && params.data.week_end) {
          return params.data.week_start === params.data.week_end 
            ? `${params.data.week_start}` 
            : `${params.data.week_start}-${params.data.week_end}`;
        }
        return params.data.week || '';
      },
    },

    // DraftKings Salary
    {
      headerName: 'DK$',
      field: 'dk_salary',
      width: 60,
      pinned: 'left',
      headerTooltip: 'DraftKings Salary (Average for week range)',
      valueFormatter: (params: ValueFormatterParams) => {
        if (!params.value) return '-';
        return `$${params.value.toLocaleString()}`;
      },
      cellStyle: { 
        color: '#000000',
        textAlign: 'center',
        fontWeight: '500'
      }
    },

    // Snap Counts
    {
      headerName: 'Snp',
      field: 'total_offense_snaps',
      width: 60,
      pinned: 'left',
      headerTooltip: 'Total Offensive Snaps',
      cellStyle: (params: any) => {
        const snapCount = params.value || 0;
        const snapPct = params.data.avg_offense_pct || 0;
        const percentage = snapPct * 100;
        const colorIntensity = Math.min(percentage / 100, 1);
        return {
          background: `rgba(34, 197, 94, ${colorIntensity * 0.3})`,
          borderRadius: '3px',
          textAlign: 'center',
          color: '#000000'
        };
      }
    },

    // Fantasy Points
    {
      headerName: 'FPTS',
      field: 'fantasy_points_ppr',
      width: 65,
      valueFormatter: (params: ValueFormatterParams) => params.value?.toFixed(1) || '0.0',
      cellClass: 'fantasy-points performance-cell',
      sort: 'desc',
      headerTooltip: 'Fantasy Points (1pt PPR)',
      cellStyle: (params: any) => {
        const value = params.value || 0;
        const maxValue = 60;
        const percentage = Math.min((value / maxValue) * 100, 100);
        return {
          background: `linear-gradient(90deg, rgba(34, 197, 94, 0.2) ${percentage}%, transparent ${percentage}%)`,
          position: 'relative',
          color: '#000000'
        };
      }
    },

    // Passing Stats
    {
      headerName: 'Passing',
      headerClass: 'passing-header',
      children: [
        {
          headerName: 'CMP',
          field: 'completions',
          width: 50,
          headerTooltip: 'Completions',
          cellStyle: { color: '#000000' }
        },
        {
          headerName: 'ATT',
          field: 'attempts',
          width: 50,
          headerTooltip: 'Attempts',
          cellStyle: { color: '#000000' }
        },
        {
          headerName: 'YDS',
          field: 'passing_yards',
          width: 60,
          headerTooltip: 'Passing Yards',
          valueFormatter: (params: ValueFormatterParams) => params.value?.toFixed(0) || '0',
          cellStyle: { color: '#000000' }
        },
        {
          headerName: 'TD',
          field: 'passing_tds',
          width: 40,
          headerTooltip: 'Passing Touchdowns',
          cellStyle: { color: '#000000' }
        },
        {
          headerName: 'INT',
          field: 'interceptions',
          width: 40,
          headerTooltip: 'Interceptions',
          cellStyle: { color: '#000000' }
        }
      ]
    },

    // Rushing Stats
    {
      headerName: 'Rushing',
      headerClass: 'rushing-header',
      children: [
        {
          headerName: 'ATT',
          field: 'rushing_attempts',
          width: 50,
          headerTooltip: 'Rushing Attempts',
          cellStyle: { color: '#000000' }
        },
        {
          headerName: 'YDS',
          field: 'rushing_yards',
          width: 60,
          headerTooltip: 'Rushing Yards',
          valueFormatter: (params: ValueFormatterParams) => params.value?.toFixed(0) || '0',
          cellStyle: { color: '#000000' }
        },
        {
          headerName: 'TD',
          field: 'rushing_tds',
          width: 40,
          headerTooltip: 'Rushing Touchdowns',
          cellStyle: { color: '#000000' }
        }
      ]
    },

    // Receiving Stats
    {
      headerName: 'Receiving',
      headerClass: 'receiving-header',
      children: [
        {
          headerName: 'TGT',
          field: 'targets',
          width: 50,
          headerTooltip: 'Targets',
          cellStyle: { color: '#000000' }
        },
        {
          headerName: 'REC',
          field: 'receptions',
          width: 50,
          headerTooltip: 'Receptions',
          cellStyle: { color: '#000000' }
        },
        {
          headerName: 'YDS',
          field: 'receiving_yards',
          width: 60,
          headerTooltip: 'Receiving Yards',
          valueFormatter: (params: ValueFormatterParams) => params.value?.toFixed(0) || '0',
          cellStyle: { color: '#000000' }
        },
        {
          headerName: 'TD',
          field: 'receiving_tds',
          width: 40,
          headerTooltip: 'Receiving Touchdowns',
          cellStyle: { color: '#000000' }
        }
      ]
    },

    // Advanced Stats
    {
      headerName: 'Advanced',
      headerClass: 'advanced-header',
      children: [
        {
          headerName: 'G',
          field: 'games_played',
          width: 40,
          headerTooltip: 'Games Played in Range',
          cellStyle: { color: '#000000' }
        }
      ]
    }
  ], [])

  // Grid ready handler
  const onGridReady = useCallback((params: GridReadyEvent) => {
    setGridApi(params.api)
  }, [])

  // Apply quick filter
  useEffect(() => {
    if (gridApi) {
      gridApi.setGridOption('quickFilterText', quickFilter)
    }
  }, [gridApi, quickFilter])

  // Export to CSV
  const exportToCsv = () => {
    if (gridApi) {
      const filename = `nfl-stats-${selectedSeason}-weeks-${weekRange.min}-${weekRange.max}.csv`
      gridApi.exportDataAsCsv({ fileName: filename })
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      <div className="h-screen flex flex-col">
        {/* Header - Compact */}
        <div className="bg-gradient-to-r from-blue-600/20 to-purple-600/20 border-b border-white/10 px-4 py-3">
          <h1 className="text-2xl font-bold text-white">Fantasy Football Stats</h1>
        </div>

        {/* Main Layout Container */}
        <div className="flex-1 flex">
          {/* Main Content Area */}
          <div className="flex-1 p-4">
            {/* Filter Section - Positioned above left columns only */}
            <div className="mb-4">
              <div className="bg-slate-800/60 rounded-lg p-4 border border-white/10" style={{ maxWidth: '500px' }}>
                {/* Tab Buttons */}
                <div className="flex gap-2 mb-4">
                  <button className="px-4 py-1.5 bg-blue-500/90 hover:bg-blue-500 text-white rounded-full text-xs font-semibold tracking-wide">
                    Season
                  </button>
                  <button className="px-4 py-1.5 bg-emerald-500/90 hover:bg-emerald-500 text-white rounded-full text-xs font-semibold tracking-wide">
                    Game
                  </button>
                  <button className="px-4 py-1.5 bg-purple-500/90 hover:bg-purple-500 text-white rounded-full text-xs font-semibold tracking-wide">
                    Trends
                  </button>
                </div>

                {/* Filters Grid */}
                <div className="space-y-3">
                  {/* Season Dropdown */}
                  <select
                    value={`${selectedSeason} Regular Season`}
                    onChange={(e) => {
                      const year = parseInt(e.target.value.split(' ')[0])
                      setSelectedSeason(year)
                    }}
                    className="w-full px-4 py-3 bg-white/5 border border-white/10 rounded-lg text-white focus:outline-none focus:border-blue-500"
                  >
                    <option value="2024 Regular Season">2024 Regular Season</option>
                    <option value="2025 Regular Season">2025 Regular Season</option>
                  </select>

                  {/* Week Range Dropdowns */}
                  <div className="flex items-center gap-2">
                    <select
                      value={`Week ${weekRange.min}`}
                      onChange={(e) => {
                        const week = parseInt(e.target.value.split(' ')[1])
                        setWeekRange({...weekRange, min: week})
                      }}
                      className="flex-1 px-4 py-3 bg-white/5 border border-white/10 rounded-lg text-white focus:outline-none focus:border-blue-500"
                    >
                      {Array.from({length: 22}, (_, i) => (
                        <option key={i+1} value={`Week ${i+1}`}>Week {i+1}</option>
                      ))}
                    </select>
                    <span className="text-slate-400 text-sm">to</span>
                    <select
                      value={`Week ${weekRange.max}`}
                      onChange={(e) => {
                        const week = parseInt(e.target.value.split(' ')[1])
                        setWeekRange({...weekRange, max: week})
                      }}
                      className="flex-1 px-4 py-3 bg-white/5 border border-white/10 rounded-lg text-white focus:outline-none focus:border-blue-500"
                    >
                      {Array.from({length: 22}, (_, i) => (
                        <option key={i+1} value={`Week ${i+1}`}>Week {i+1}</option>
                      ))}
                    </select>
                  </div>

                  {/* Position Dropdown */}
                  <select
                    value={selectedPosition || 'All Players'}
                    onChange={(e) => {
                      const value = e.target.value === 'All Players' ? undefined : e.target.value
                      setSelectedPosition(value)
                    }}
                    className="w-full px-4 py-3 bg-white/5 border border-white/10 rounded-lg text-white focus:outline-none focus:border-blue-500"
                  >
                    <option value="All Players">All Players</option>
                    <option value="QB">Quarterbacks</option>
                    <option value="RB">Running Backs</option>
                    <option value="WR">Wide Receivers</option>
                    <option value="TE">Tight Ends</option>
                  </select>

                  {/* Team Dropdown */}
                  <select
                    value={selectedTeam || 'All Teams'}
                    onChange={(e) => {
                      const value = e.target.value === 'All Teams' ? undefined : e.target.value
                      setSelectedTeam(value)
                    }}
                    className="w-full px-4 py-3 bg-white/5 border border-white/10 rounded-lg text-white focus:outline-none focus:border-blue-500"
                  >
                    <option value="All Teams">All Teams</option>
                    {metadata?.teams.map((team) => (
                      <option key={team} value={team}>{team}</option>
                    ))}
                  </select>

                  {/* Scoring Type Dropdown */}
                  <select
                    value="PPR"
                    className="w-full px-4 py-3 bg-white/5 border border-white/10 rounded-lg text-white focus:outline-none focus:border-blue-500"
                  >
                    <option value="PPR">PPR</option>
                    <option value="Half PPR">Half PPR</option>
                    <option value="Standard">Standard</option>
                  </select>

                  {/* Apply Filters Button */}
                  <button
                    onClick={() => {
                      // Filters auto-apply but this button can trigger additional actions
                      console.log('Filters applied')
                    }}
                    className="w-full py-3 bg-slate-700/50 hover:bg-slate-600/50 text-white font-medium rounded-lg transition-colors flex items-center justify-center gap-2"
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z" />
                    </svg>
                    Apply Filters
                  </button>
                </div>

                {/* Search Box */}
                <div className="mt-3 relative">
                  <input
                    type="text"
                    placeholder="Search players..."
                    value={quickFilter}
                    onChange={(e) => setQuickFilter(e.target.value)}
                    className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-slate-400 focus:outline-none focus:border-blue-500 text-sm"
                  />
                  <svg className="absolute right-3 top-2.5 w-4 h-4 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                  </svg>
                </div>
              </div>
            </div>

            {/* Data Grid */}
            <div className="ag-theme-alpine-dark" style={{ height: 'calc(100vh - 320px)', width: '100%' }}>
              <AgGridReact
                ref={gridRef}
                rowData={playerStats}
                columnDefs={columnDefs}
                onGridReady={onGridReady}
                defaultColDef={{
                  sortable: true,
                  filter: true,
                  resizable: true,
                }}
                suppressMenuHide={true}
                enableRangeSelection={true}
                rowSelection="multiple"
                pagination={true}
                paginationPageSize={50}
                animateRows={true}
                suppressHorizontalScroll={false}
                enableCellTextSelection={true}
                loading={isLoading}
                onRowClicked={(event) => {
                  // Player detail popup would go here
                  console.log('Player clicked:', event.data)
                  alert(`Player Details:\n${event.data.player_display_name}\n${event.data.position} - ${event.data.team}\nFantasy Points: ${event.data.fantasy_points_ppr?.toFixed(1)}`)
                }}
              />
            </div>

            {/* Export Button */}
            <div className="mt-4 flex justify-end">
              <button
                onClick={exportToCsv}
                className="px-6 py-2 bg-green-600 hover:bg-green-700 text-white font-medium rounded-lg transition-colors"
              >
                Export to CSV
              </button>
            </div>
          </div>

          {/* RIGHT DOCK - Game Matchups */}
          <div className="w-[200px] bg-slate-800/50 border-l border-white/10 p-3 overflow-y-auto">
            <h3 className="text-sm font-bold text-slate-300 mb-3">WEEK 3 GAMES</h3>
            <div className="space-y-2">
              {upcomingGames?.map((game) => (
                <div key={game.game_id} className="bg-slate-700/50 rounded-lg p-2">
                  <div className="text-xs text-white font-medium text-center">
                    {game.away_team}
                    <span className="text-slate-400 mx-1">@</span>
                    {game.home_team}
                  </div>
                  <div className="text-xs text-slate-400 text-center mt-1">
                    {game.game_time}
                  </div>
                  <div className="text-xs text-slate-300 text-center mt-1">
                    <div className="text-green-400">{game.spread}</div>
                    <div className="text-blue-400">O/U {game.total}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default App