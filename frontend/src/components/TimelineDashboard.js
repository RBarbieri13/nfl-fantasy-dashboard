import React, { useState, useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { TimelineControls } from "./TimelineControls";
import { PlayerRowTimeline } from "./PlayerRowTimeline";
import { LoadingSpinner } from "./LoadingSpinner";
import { ErrorMessage } from "./ErrorMessage";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

export const TimelineDashboard = () => {
  const [selectedTeam, setSelectedTeam] = useState("ATL");
  const [selectedWeeks, setSelectedWeeks] = useState([14, 15, 16, 17, 18]);
  const [selectedSeason, setSelectedSeason] = useState("2024-regular");
  const [collapsedWeeks, setCollapsedWeeks] = useState(new Set());
  const [selectedStats, setSelectedStats] = useState([]);

  // Load selectedStats from localStorage on mount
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
        console.error('Error loading saved stats:', e);
      }
    }
    // Default stats if none saved — spreadsheet-style order like mockup
    const spreadsheetOrder = ['salary', 'fantasyPoints', 'snapCount', 'rushAtt', 'rushYards', 'rushTD', 'comboAttTgt', 'comboPatRec', 'comboYds', 'comboTD'];
    setSelectedStats(spreadsheetOrder);
  }, []);

  // Fetch teams
  const { data: teamsData, isLoading: teamsLoading } = useQuery({
    queryKey: ["teams", selectedSeason],
    queryFn: async () => {
      const response = await fetch(`${BACKEND_URL}/api/teams?season=${selectedSeason}`);
      if (!response.ok) throw new Error("Failed to fetch teams");
      return response.json();
    },
  });

  // Fetch timeline data for all selected weeks
  const { data: timelineData, isLoading: timelineLoading, error } = useQuery({
    queryKey: ["timeline", selectedTeam, selectedWeeks, selectedSeason],
    queryFn: async () => {
      // Fetch data for all selected weeks
      const weekPromises = selectedWeeks.map(async (week) => {
        const response = await fetch(
          `${BACKEND_URL}/api/timeline?team=${selectedTeam}&center_week=${week}&season=${selectedSeason}`
        );
        if (!response.ok) throw new Error(`Failed to fetch data for week ${week}`);
        const data = await response.json();
        return { week, data: data.timeline[`week_${week}`] };
      });
      const weekResults = await Promise.all(weekPromises);
      // Organize data by week
      const timeline = {};
      weekResults.forEach(({ week, data }) => {
        timeline[`week_${week}`] = data;
      });
      return {
        team: selectedTeam,
        season: selectedSeason,
        weeks: selectedWeeks,
        timeline
      };
    },
    enabled: !!selectedTeam && selectedWeeks.length > 0,
  });

  // Fetch seasons
  const { data: seasonsData } = useQuery({
    queryKey: ["seasons"],
    queryFn: async () => {
      const response = await fetch(`${BACKEND_URL}/api/seasons`);
      if (!response.ok) throw new Error("Failed to fetch seasons");
      return response.json();
    },
  });

  const toggleWeekCollapse = (week) => {
    const newCollapsed = new Set(collapsedWeeks);
    if (newCollapsed.has(week)) {
      newCollapsed.delete(week);
    } else {
      newCollapsed.add(week);
    }
    setCollapsedWeeks(newCollapsed);
  };

  if (error) {
    return <ErrorMessage error={error} />;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="mx-auto px-2 py-3 max-w-[98vw]">
        {/* Compact Header */}
        <div className="mb-4">
          <h1 className="text-2xl font-bold text-gray-900 mb-1">
            Fantasy Football Timeline
          </h1>
          <p className="text-sm text-gray-600">
            Spreadsheet-style weekly view • Ordered like mockup ($, FPTS, Snaps, Rushing, Passing/Receiving)
          </p>
        </div>

        {/* Compact & Collapsible Controls */}
        <TimelineControls
          selectedTeam={selectedTeam}
          setSelectedTeam={setSelectedTeam}
          selectedWeeks={selectedWeeks}
          setSelectedWeeks={setSelectedWeeks}
          selectedSeason={selectedSeason}
          setSelectedSeason={setSelectedSeason}
          teams={teamsData?.teams || []}
          seasons={seasonsData?.seasons || []}
          isLoading={teamsLoading}
          selectedStats={selectedStats}
          setSelectedStats={setSelectedStats}
        />

        {/* Player Timeline View */}
        {timelineLoading ? (
          <LoadingSpinner />
        ) : timelineData ? (
          <PlayerRowTimeline 
            data={timelineData}
            collapsedWeeks={collapsedWeeks}
            toggleWeekCollapse={toggleWeekCollapse}
            selectedStats={selectedStats}
          />
        ) : (
          <div className="text-center py-12">
            <p className="text-gray-500">Select a team and weeks to view timeline data</p>
          </div>
        )}
      </div>
    </div>
  );
};