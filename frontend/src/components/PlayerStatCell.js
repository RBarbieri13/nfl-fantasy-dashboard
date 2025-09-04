import React from "react";

export const PlayerStatCell = ({ player, zoomLevel, selectedStats }) => {
  if (!player) {
    return (
      <div className="px-1 py-1 text-center w-full">
        <div className="text-gray-400 text-xs">BYE</div>
      </div>
    );
  }

  // Formatters
  const fmtMoney = (n) => {
    if (n === null || n === undefined || n === '' || isNaN(Number(n))) return '';
    const v = Number(n);
    return `$${v.toLocaleString()}`;
  };

  // Get stat value based on stat ID
  const getStatValue = (statId) => {
    switch (statId) {
      case 'salary':
        return fmtMoney(player.DKSalary || player.salary);
      case 'fantasyPoints':
        return (player.fantasyPoints || 0).toFixed(1);
      case 'snapCount':
        return player.snaps || player.snapCount || '';
      case 'rushAtt':
        return player.rushing?.attempts || 0;
      case 'rushYards':
        return player.rushing?.yards || 0;
      case 'rushTD':
        return player.rushing?.touchdowns || 0;
      case 'comboAttTgt': {
        const isQB = player.position === 'QB';
        return isQB ? (player.passing?.attempts || 0) : (player.receiving?.targets || 0);
      }
      case 'comboPatRec': {
        const isQB = player.position === 'QB';
        return isQB ? (player.passing?.completions || 0) : (player.receiving?.receptions || 0);
      }
      case 'comboYds': {
        const isQB = player.position === 'QB';
        return isQB ? (player.passing?.yards || 0) : (player.receiving?.yards || 0);
      }
      case 'comboTD': {
        const isQB = player.position === 'QB';
        return isQB ? (player.passing?.touchdowns || 0) : (player.receiving?.touchdowns || 0);
      }
      default:
        return '-';
    }
  };

  // Conditional coloring – only FPTS uses green gradient like the mock; others neutral
  const getStatColor = (statId, value) => {
    if (statId === 'fantasyPoints') {
      const num = Number(String(value).replace(/[^0-9.\-]/g, '')) || 0;
      if (num >= 25) return 'text-green-800 font-extrabold';
      if (num >= 18) return 'text-green-700 font-bold';
      if (num >= 12) return 'text-green-600 font-semibold';
      if (num >= 8) return 'text-yellow-600 font-medium';
      if (num >= 4) return 'text-orange-600';
      return 'text-red-600';
    }
    return 'text-gray-900';
  };

  const getTextSize = () => {
    if (selectedStats.length > 6) {
      return zoomLevel === 'compact' ? 'text-[11px]' : 'text-[12px]';
    }
    return zoomLevel === 'compact' ? 'text-xs' : 'text-xs';
  };

  const getPadding = () => (selectedStats.length > 6 ? 'px-0.5 py-1' : (zoomLevel === 'compact' ? 'px-1 py-0.5' : 'px-1 py-0.5'));

  return (
    <div className={`${getPadding()} w-full`}>
      <div className={`grid gap-1 ${getTextSize()}`} style={{ gridTemplateColumns: `repeat(${selectedStats.length}, 1fr)` }}>
        {selectedStats.map((statId) => {
          const value = getStatValue(statId);
          const color = getStatColor(statId, value);
          return (
            <div key={statId} className="text-center stat-cell leading-4">
              <div className={`font-mono font-medium truncate ${color}`}>{value}</div>
            </div>
          );
        })}
      </div>
    </div>
  );
};