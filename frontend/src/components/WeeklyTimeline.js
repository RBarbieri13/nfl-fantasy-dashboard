import React from "react";
import { WeekColumn } from "./WeekColumn";

export const WeeklyTimeline = ({ data }) => {
  const { timeline, weeks, team } = data;

  return (
    <div className="bg-white rounded-lg shadow-lg border border-gray-200 overflow-hidden">
      {/* Enhanced Header */}
      <div className="px-6 py-4 bg-gradient-to-r from-gray-800 to-gray-900 text-white">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold">{team} Timeline Analysis</h2>
            <p className="text-gray-300 text-sm mt-1">
              Comprehensive player performance • Weeks {weeks[0]}-{weeks[weeks.length - 1]} • Box Score Format
            </p>
          </div>
          <div className="text-right">
            <div className="text-3xl font-bold text-blue-400">{weeks.length}</div>
            <div className="text-xs text-gray-300">WEEKS</div>
          </div>
        </div>
      </div>

      {/* Grid Layout - No padding, direct grid */}
      <div className="overflow-x-auto">
        <div className="inline-flex min-w-full">
          {weeks.map((week, index) => {
            const weekData = timeline[`week_${week}`];
            const isCenter = index === Math.floor(weeks.length / 2);
            return (
              <WeekColumn
                key={week}
                week={week}
                data={weekData}
                isCenter={isCenter}
                isFirst={index === 0}
                isLast={index === weeks.length - 1}
              />
            );
          })}
        </div>
      </div>
    </div>
  );
};