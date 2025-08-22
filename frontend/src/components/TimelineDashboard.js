import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { TimelineControls } from "./TimelineControls";
import { WeeklyTimeline } from "./WeeklyTimeline";
import { LoadingSpinner } from "./LoadingSpinner";
import { ErrorMessage } from "./ErrorMessage";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

export const TimelineDashboard = () => {
  const [selectedTeam, setSelectedTeam] = useState("ATL");
  const [centerWeek, setCenterWeek] = useState(16);
  const [selectedSeason, setSelectedSeason] = useState("2024-regular");

  // Fetch teams
  const { data: teamsData, isLoading: teamsLoading } = useQuery({
    queryKey: ["teams", selectedSeason],
    queryFn: async () => {
      const response = await fetch(`${BACKEND_URL}/api/teams?season=${selectedSeason}`);
      if (!response.ok) throw new Error("Failed to fetch teams");
      return response.json();
    },
  });

  // Fetch timeline data
  const { data: timelineData, isLoading: timelineLoading, error } = useQuery({
    queryKey: ["timeline", selectedTeam, centerWeek, selectedSeason],
    queryFn: async () => {
      const response = await fetch(
        `${BACKEND_URL}/api/timeline?team=${selectedTeam}&center_week=${centerWeek}&season=${selectedSeason}`
      );
      if (!response.ok) throw new Error("Failed to fetch timeline data");
      return response.json();
    },
    enabled: !!selectedTeam,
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

  if (error) {
    return <ErrorMessage error={error} />;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-6">
        {/* Header */}
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Fantasy Football Timeline Dashboard
          </h1>
          <p className="text-gray-600">
            Week-by-week player performance analysis with maximum data density
          </p>
        </div>

        {/* Controls */}
        <TimelineControls
          selectedTeam={selectedTeam}
          setSelectedTeam={setSelectedTeam}
          centerWeek={centerWeek}
          setCenterWeek={setCenterWeek}
          selectedSeason={selectedSeason}
          setSelectedSeason={setSelectedSeason}
          teams={teamsData?.teams || []}
          seasons={seasonsData?.seasons || []}
          isLoading={teamsLoading}
        />

        {/* Timeline View */}
        {timelineLoading ? (
          <LoadingSpinner />
        ) : timelineData ? (
          <WeeklyTimeline data={timelineData} />
        ) : (
          <div className="text-center py-12">
            <p className="text-gray-500">Select a team to view timeline data</p>
          </div>
        )}
      </div>
    </div>
  );
};