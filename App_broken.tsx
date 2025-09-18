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
  })

  // Fetch player stats with week range support
  const { data: playerStats, isLoading } = useQuery({
    queryKey: ['playerStats', selectedSeason, weekRange, selectedTeam, selectedPosition],
    queryFn: () => fetchPlayerStatsRange(selectedSeason, weekRange, selectedTeam, selectedPosition),
  })

  // Column definitions with enhanced headers
  const columnDefs = useMemo<ColDef[]>(() => [
    // Player Info
    {
      headerName: 'Player',
      field: 'player_display_name',
      pinned: 'left',
      width: 140,
      cellClass: 'font-semibold',
      checkboxSelection: true,
      headerCheckboxSelection: true,
      floatingFilter: true,
      headerTooltip: 'Player Name - Click to sort alphabetically',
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
      headerClass: 'rotated-header',
      valueGetter: (params: any) => {
        if (params.data.week_start && params.data.week_end) {
          return params.data.week_start === params.data.week_end 
            ? `${params.data.week_start}` 
            : `${params.data.week_start}-${params.data.week_end}`;
        }
        return params.data.week || '';
      },
    },

    // Fantasy Points (PPR Only)
    {
      headerName: 'PPR',
      field: 'fantasy_points_ppr',
      width: 65,
      valueFormatter: (params: ValueFormatterParams) => params.value?.toFixed(1) || '0.0',
      cellClass: 'fantasy-points',
      sort: 'desc',
      headerTooltip: 'Fantasy Points (1pt PPR)',
      cellRenderer: (params: any) => {
        const value = params.value || 0;
        const maxValue = 60; // Reasonable max for scaling
        const percentage = Math.min((value / maxValue) * 100, 100);
        return `
          <div style="position: relative; height: 100%; display: flex; align-items: center;">
            <div class="performance-bar" style="width: ${percentage}%"></div>
            <span style="position: relative; z-index: 1;">${value.toFixed(1)}</span>
          </div>
        `;
      }
    },

    // Passing Stats
    {
      headerName: 'Passing',
      children: [
        {
          headerName: 'C',
          field: 'completions',
          width: 40,
          headerTooltip: 'Completions',
          headerClass: 'rotated-header',
        },
        {
          headerName: 'A',
          field: 'attempts',
          width: 40,
          headerTooltip: 'Attempts',
          headerClass: 'rotated-header',
        },
        {
          headerName: 'Yds',
          field: 'passing_yards',
          width: 55,
          cellClass: 'stat-highlight',
          headerTooltip: 'Passing Yards',
        },
        {
          headerName: 'TD',
          field: 'passing_tds',
          width: 40,
          cellClass: 'td-cell',
          headerTooltip: 'Passing Touchdowns',
          headerClass: 'rotated-header',
        },
        {
          headerName: 'INT',
          field: 'interceptions',
          width: 40,
          cellClass: (params: CellClassParams) => params.value > 0 ? 'negative-stat' : '',
          headerTooltip: 'Interceptions',
          headerClass: 'narrow-header',
        },
        {
          headerName: 'Air',
          field: 'passing_air_yards',
          width: 50,
          hide: true,
          headerTooltip: 'Air Yards',
        },
        {
          headerName: 'YAC',
          field: 'passing_yards_after_catch',
          width: 50,
          hide: true,
          headerTooltip: 'Yards After Catch',
        },
        {
          headerName: '1st',
          field: 'passing_first_downs',
          width: 40,
          hide: true,
          headerTooltip: 'First Downs',
          headerClass: 'rotated-header',
        },
      ],
    },

    // Rushing Stats
    {
      headerName: 'Rushing',
      children: [
        {
          headerName: 'A',
          field: 'rushing_attempts',
          width: 40,
          headerTooltip: 'Rush Attempts',
          headerClass: 'rotated-header',
        },
        {
          headerName: 'Yds',
          field: 'rushing_yards',
          width: 55,
          cellClass: 'stat-highlight',
          headerTooltip: 'Rushing Yards',
        },
        {
          headerName: 'TD',
          field: 'rushing_tds',
          width: 40,
          cellClass: 'td-cell',
          headerTooltip: 'Rushing Touchdowns',
          headerClass: 'rotated-header',
        },
        {
          headerName: '1st',
          field: 'rushing_first_downs',
          width: 40,
          hide: true,
          headerTooltip: 'First Downs',
          headerClass: 'rotated-header',
        },
      ],
    },

    // Receiving Stats
    {
      headerName: 'Receiving',
      children: [
        {
          headerName: 'T',
          field: 'targets',
          width: 40,
          headerTooltip: 'Targets',
          headerClass: 'rotated-header',
        },
        {
          headerName: 'R',
          field: 'receptions',
          width: 40,
          cellClass: 'stat-highlight',
          headerTooltip: 'Receptions',
          headerClass: 'rotated-header',
        },
        {
          headerName: 'Yds',
          field: 'receiving_yards',
          width: 55,
          cellClass: 'stat-highlight',
          headerTooltip: 'Receiving Yards',
        },
        {
          headerName: 'TD',
          field: 'receiving_tds',
          width: 40,
          cellClass: 'td-cell',
          headerTooltip: 'Receiving Touchdowns',
          headerClass: 'rotated-header',
        },
        {
          headerName: '1st',
          field: 'receiving_first_downs',
          width: 40,
          hide: true,
          headerTooltip: 'First Downs',
          headerClass: 'rotated-header',
        },
      ],
    },

    // Advanced Stats
    {
      headerName: 'Advanced',
      children: [
        {
          headerName: 'T%',
          field: 'target_share',
          width: 50,
          valueFormatter: (params: ValueFormatterParams) => 
            params.value ? `${(params.value * 100).toFixed(1)}%` : '0%',
          hide: true,
          headerTooltip: 'Target Share Percentage',
        },
        {
          headerName: 'A%',
          field: 'air_yards_share',
          width: 50,
          valueFormatter: (params: ValueFormatterParams) => 
            params.value ? `${(params.value * 100).toFixed(1)}%` : '0%',
          hide: true,
          headerTooltip: 'Air Yards Share Percentage',
        },
        {
          headerName: 'RACR',
          field: 'racr',
          width: 55,
          valueFormatter: (params: ValueFormatterParams) => params.value?.toFixed(2) || '0.00',
          hide: true,
          headerTooltip: 'Receiver Air Conversion Ratio',
        },
        {
          headerName: 'WOPR',
          field: 'wopr',
          width: 55,
          valueFormatter: (params: ValueFormatterParams) => params.value?.toFixed(2) || '0.00',
          hide: true,
          headerTooltip: 'Weighted Opportunity Rating',
        },
      ],
    },

    // Snap Counts
    {
      headerName: 'Snap Counts',
      children: [
        {
          headerName: 'Off',
          field: 'total_offense_snaps',
          width: 50,
          cellClass: 'stat-highlight',
          headerTooltip: 'Total Offensive Snaps',
          headerClass: 'narrow-header',
        },
        {
          headerName: 'Off%',
          field: 'avg_offense_pct',
          width: 55,
          valueFormatter: (params: ValueFormatterParams) => 
            params.value ? `${(params.value * 100).toFixed(0)}%` : '0%',
          cellClass: 'stat-highlight',
          headerTooltip: 'Average Offensive Snap Percentage',
          cellRenderer: (params: any) => {
            const value = params.value || 0;
            const percentage = value * 100;
            const colorIntensity = Math.min(percentage / 100, 1);
            const bgColor = `rgba(34, 197, 94, ${colorIntensity * 0.3})`; // Green with varying opacity
            return `
              <div style="position: relative; height: 100%; display: flex; align-items: center; background: ${bgColor}; border-radius: 3px;">
                <span style="position: relative; z-index: 1; width: 100%; text-align: center;">${percentage.toFixed(0)}%</span>
              </div>
            `;
          }
        },
        {
          headerName: 'Def',
          field: 'total_defense_snaps',
          width: 50,
          headerTooltip: 'Total Defensive Snaps',
          headerClass: 'narrow-header',
        },
        {
          headerName: 'ST',
          field: 'total_st_snaps',
          width: 45,
          headerTooltip: 'Total Special Teams Snaps',
          headerClass: 'rotated-header',
        },
        {
          headerName: 'G',
          field: 'games_played',
          width: 40,
          cellClass: 'stat-highlight',
          headerTooltip: 'Games Played in Range',
          headerClass: 'rotated-header',
        },
      ],
    },
  ], [])

  // Default column definition
  const defaultColDef = useMemo(() => ({
    sortable: true,
    filter: true,
    resizable: true,
    floatingFilter: false, // Disabled by default, only enabled for specific columns
    suppressMenu: false,
    enableRowGroup: true,
    enablePivot: true,
    enableValue: true,
  }), [])

  // Grid options
  const onGridReady = useCallback((params: GridReadyEvent) => {
    setGridApi(params.api)
  }, [])

  // Export to CSV
  const exportToCsv = useCallback(() => {
    if (gridApi) {
      gridApi.exportDataAsCsv({
        fileName: `nfl-stats-${selectedSeason}-week${weekRange.min}-${weekRange.max}.csv`,
      })
    }
  }, [gridApi, selectedSeason, weekRange])

  // Auto-size columns
  const autoSizeAll = useCallback((skipHeader: boolean) => {
    if (gridApi) {
      const allColumnIds: string[] = []
      gridApi.getColumns()?.forEach(column => {
        allColumnIds.push(column.getId())
      })
      gridApi.autoSizeColumns(allColumnIds, skipHeader)
    }
  }, [gridApi])

  // Apply quick filter
  useEffect(() => {
    if (gridApi) {
      gridApi.setGridOption('quickFilterText', quickFilter)
    }
  }, [gridApi, quickFilter])

  return (
    <div className="app">
      {/* Header */}
      <header className="app-header">
        <div className="header-left">
          <h1>🏈 NFL Stats Dashboard</h1>
          <span className="subtitle">Advanced Grid Analytics</span>
        </div>
        <div className="header-right">
          {metadata && (
            <div className="metadata-info">
              <span>{metadata.total_records.toLocaleString()} records</span>
              <span className="separator">•</span>
              <span>Last updated: {new Date(metadata.last_updated).toLocaleTimeString()}</span>
            </div>
          )}
        </div>
      </header>

      {/* Controls */}
      <div className="controls">
        <div className="filter-controls">
          <select 
            value={selectedSeason} 
            onChange={(e) => setSelectedSeason(Number(e.target.value))}
            className="control-select"
          >
            {metadata?.seasons.map(season => (
              <option key={season} value={season}>{season} Season</option>
            ))}
          </select>

          {/* Enhanced Week Range Slider */}
          <div className="week-range-container">
            <div className="week-range-header">
              <span className="week-range-label">Week Range</span>
              <div className="week-range-display">
                <span className="week-badge">
                  Week {weekRange.min}
                </span>
                <span className="range-connector">to</span>
                <span className="week-badge">
                  Week {weekRange.max}
                </span>
              </div>
            </div>
            
            <div className="dual-range-slider">
              <div className="slider-track">
                <div 
                  className="slider-range" 
                  style={{
                    left: `${((weekRange.min - 1) / 21) * 100}%`,
                    width: `${((weekRange.max - weekRange.min + 1) / 22) * 100}%`
                  }}
                />
              </div>
              
              <input
                type="range"
                min="1"
                max="22"
                value={weekRange.min}
                onChange={(e) => {
                  const newMin = Number(e.target.value)
                  if (newMin <= weekRange.max) {
                    setWeekRange({...weekRange, min: newMin})
                  }
                }}
                className="range-slider range-min"
              />
              
              <input
                type="range"
                min="1"
                max="22"
                value={weekRange.max}
                onChange={(e) => {
                  const newMax = Number(e.target.value)
                  if (newMax >= weekRange.min) {
                    setWeekRange({...weekRange, max: newMax})
                  }
                }}
                className="range-slider range-max"
              />
            </div>
            
            <div className="week-range-labels">
              <span>Week 1</span>
              <span>Week 11</span>
              <span>Week 22</span>
            </div>
            
            <div className="week-presets">
              <button 
                className="preset-btn"
                onClick={() => setWeekRange({min: 1, max: 17})}
              >
                Regular Season
              </button>
              <button 
                className="preset-btn"
                onClick={() => setWeekRange({min: 18, max: 22})}
              >
                Playoffs
              </button>
              <button 
                className="preset-btn"
                onClick={() => setWeekRange({min: 1, max: 22})}
              >
                Full Season
              </button>
            </div>
          </div>

          <select 
            value={selectedTeam || ''} 
            onChange={(e) => setSelectedTeam(e.target.value || undefined)}
            className="control-select"
          >
            <option value="">All Teams</option>
            {metadata?.teams.map(team => (
              <option key={team} value={team}>{team}</option>
            ))}
          </select>

          <select 
            value={selectedPosition || ''} 
            onChange={(e) => setSelectedPosition(e.target.value || undefined)}
            className="control-select"
          >
            <option value="">All Positions</option>
            {metadata?.positions.filter(pos => ['QB', 'RB', 'WR', 'TE'].includes(pos)).map(position => (
              <option key={position} value={position}>{position}</option>
            ))}
          </select>
        </div>

        <div className="action-controls">
          <input
            type="text"
            placeholder="Quick filter..."
            value={quickFilter}
            onChange={(e) => setQuickFilter(e.target.value)}
            className="quick-filter"
          />
          <button onClick={() => autoSizeAll(false)} className="btn btn-secondary">
            Auto Size
          </button>
          <button onClick={exportToCsv} className="btn btn-primary">
            Export CSV
          </button>
        </div>
      </div>

      {/* Grid Status Bar */}
      <div className="grid-status-bar">
        {playerStats && (
          <>
            <span className="status-item">
              <strong>{playerStats.length}</strong> players loaded
            </span>
            <span className="status-item">
              <strong>{gridApi?.getSelectedNodes().length || 0}</strong> selected
            </span>
            <span className="status-item">
              Scoring: <strong>1pt PPR</strong>
            </span>
          </>
        )}
      </div>

      {/* AG Grid */}
      <div className="ag-theme-balham-dark grid-container">
        <AgGridReact
          ref={gridRef}
          rowData={playerStats || []}
          columnDefs={columnDefs}
          defaultColDef={defaultColDef}
          onGridReady={onGridReady}
          animateRows={true}
          rowSelection="multiple"
          suppressRowClickSelection={true}
          groupSelectsChildren={true}
          groupSelectsFiltered={true}
          suppressAggFuncInHeader={true}
          autoGroupColumnDef={{
            headerName: 'Group',
            minWidth: 200,
            cellRendererParams: {
              suppressCount: false,
            },
          }}
          statusBar={{
            statusPanels: [
              { statusPanel: 'agTotalAndFilteredRowCountComponent', align: 'left' },
              { statusPanel: 'agTotalRowCountComponent', align: 'center' },
              { statusPanel: 'agFilteredRowCountComponent', align: 'center' },
              { statusPanel: 'agSelectedRowCountComponent', align: 'center' },
              { statusPanel: 'agAggregationComponent', align: 'right' },
            ],
          }}
          sideBar={{
            toolPanels: [
              {
                id: 'columns',
                labelDefault: 'Columns',
                labelKey: 'columns',
                iconKey: 'columns',
                toolPanel: 'agColumnsToolPanel',
                minWidth: 225,
                width: 225,
                maxWidth: 400,
              },
              {
                id: 'filters',
                labelDefault: 'Filters',
                labelKey: 'filters',
                iconKey: 'filter',
                toolPanel: 'agFiltersToolPanel',
                minWidth: 180,
                width: 250,
                maxWidth: 400,
              },
            ],
            position: 'right',
            defaultToolPanel: '',
          }}
          loading={isLoading}
          loadingOverlayComponent={() => <div>Loading NFL data...</div>}
          noRowsOverlayComponent={() => <div>No data available</div>}
          enableRangeSelection={true}
          enableCharts={true}
          enableRangeHandle={true}
          fillHandleDirection="y"
          rowHeight={32}
          headerHeight={40}
          floatingFiltersHeight={40}
          groupHeaderHeight={40}
          pivotHeaderHeight={40}
          pivotGroupHeaderHeight={50}
        />
      </div>
    </div>
  )
}

export default App
