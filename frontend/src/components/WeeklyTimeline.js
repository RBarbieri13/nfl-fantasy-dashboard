import React from "react";
import { WeekColumn } from "./WeekColumn";

export const WeeklyTimeline = ({ data }) => {
  const { timeline, weeks, team } = data;

  return (
    <div className="bg-white rounded-lg shadow-sm border overflow-x-auto">
      {/* Header */}
      <div className="px-6 py-4 border-b bg-gray-50">
        <h2 className="text-xl font-semibold text-gray-900">
          {team} - Weekly Player Performance
        </h2>
        <p className="text-sm text-gray-600 mt-1">
          Detailed statistics across {weeks.length} weeks with box score format
        </p>
      </div>

      {/* Timeline Grid */}
      <div className="p-6">
        <div className="flex gap-4 min-w-full">
          {weeks.map((week) => {
            const weekData = timeline[`week_${week}`];
            return (
              <WeekColumn
                key={week}
                week={week}
                data={weekData}
                isCenter={week === Math.floor((weeks[0] + weeks[weeks.length - 1]) / 2)}
              />
            );
          })}
        </div>
      </div>
    </div>
  );
};