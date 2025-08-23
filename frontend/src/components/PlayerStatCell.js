import React from "react";

export const PlayerStatCell = ({ player, zoomLevel, selectedStats }) => {
  if (!player) {
    return (
      &lt;div className="px-1 py-1 text-center w-full"&gt;
        &lt;div className="text-gray-400 text-xs"&gt;BYE&lt;/div&gt;
      &lt;/div&gt;
    );
  }

  // Helpers
  const clamp = (v, min, max) =&gt; Math.max(min, Math.min(max, v));

  // Get stat value based on stat ID
  const getStatValue = (statId) =&gt; {
    switch (statId) {
      case 'fantasyPoints':
        return (player.fantasyPoints || 0).toFixed(1);
      case 'opponent':
        return player.opponent ? `${player.isHome ? 'vs' : '@'}${player.opponent}` : '-';
      case 'gameResult':
        return player.gameResult?.result || '-';
      case 'passCompAtt':
        return `${player.passing?.completions || 0}/${player.passing?.attempts || 0}`;
      case 'passYards':
        return player.passing?.yards || 0;
      case 'passTD':
        return player.passing?.touchdowns || 0;
      case 'passInt':
        return player.passing?.interceptions || 0;
      case 'passRating':
        return (player.passing?.rating || 0).toFixed(1);
      case 'rushAtt':
        return player.rushing?.attempts || 0;
      case 'rushYards':
        return player.rushing?.yards || 0;
      case 'rushTD':
        return player.rushing?.touchdowns || 0;
      case 'rushLong':
        return player.rushing?.longRush || 0;
      case 'recTargets':
        return player.receiving?.targets || 0;
      case 'recCatches':
        return player.receiving?.receptions || 0;
      case 'recYards':
        return player.receiving?.yards || 0;
      case 'recTD':
        return player.receiving?.touchdowns || 0;
      case 'recLong':
        return player.receiving?.longReception || 0;
      case 'targetShare':
        return '12%'; // Mock data
      case 'redZone':
        return `${(player.receiving?.targets || 0) &gt; 5 ? '2' : '1'}/${(player.rushing?.attempts || 0) &gt; 10 ? '1' : '0'}`;
      case 'snapCount':
        return Math.floor(Math.random() * 40) + 30; // Mock data
      case 'snapPct':
        return `${Math.floor(Math.random() * 30) + 60}%`; // Mock data
      default:
        return '-';
    }
  };

  // Conditional formatting colors
  const getStatColor = (statId, value) =&gt; {
    const num = Number(String(value).replace(/[^0-9.\-]/g, '')) || 0;

    if (statId === 'fantasyPoints') {
      if (num &gt;= 25) return 'text-green-700 font-extrabold';
      if (num &gt;= 18) return 'text-green-700 font-bold';
      if (num &gt;= 12) return 'text-green-600 font-semibold';
      if (num &gt;= 8) return 'text-yellow-600 font-medium';
      if (num &gt;= 4) return 'text-orange-600';
      return 'text-red-600';
    }

    if (statId === 'gameResult') {
      if (value === 'W') return 'text-green-600';
      if (value === 'L') return 'text-red-600';
      return 'text-gray-500';
    }

    if (statId === 'passCompAtt') {
      const a = player.passing?.attempts || 0;
      const c = player.passing?.completions || 0;
      const pct = a ? (c / a) * 100 : 0;
      if (pct &gt;= 70) return 'text-green-700 font-semibold';
      if (pct &gt;= 65) return 'text-green-600';
      if (pct &gt;= 60) return 'text-yellow-600';
      if (pct &gt;= 55) return 'text-orange-600';
      return 'text-red-600';
    }

    const positive = (good, avg, poor) =&gt; {
      if (num &gt;= good) return 'text-green-700 font-semibold';
      if (num &gt;= avg) return 'text-yellow-600';
      if (num &gt;= poor) return 'text-orange-600';
      return 'text-red-600';
    };

    const negative = (bad, meh) =&gt; {
      if (num &gt;= bad) return 'text-red-700 font-semibold';
      if (num &gt;= meh) return 'text-orange-600';
      return 'text-gray-700';
    };

    switch (statId) {
      case 'passYards':
        return positive(300, 250, 180);
      case 'passTD':
        return positive(3, 2, 1);
      case 'passInt':
        return negative(2, 1);
      case 'passRating':
        return positive(110, 95, 85);
      case 'rushAtt':
        return positive(20, 15, 8);
      case 'rushYards':
        return positive(100, 70, 40);
      case 'rushTD':
        return positive(2, 1, 0);
      case 'recTargets':
        return positive(12, 8, 5);
      case 'recCatches':
        // color by catch rate if targets available
        const t = player.receiving?.targets || 0;
        const r = player.receiving?.receptions || 0;
        const cr = t ? (r / t) * 100 : 0;
        if (cr &gt;= 75 &amp;&amp; r &gt;= 7) return 'text-green-700 font-semibold';
        if (cr &gt;= 65 &amp;&amp; r &gt;= 5) return 'text-green-600';
        if (cr &gt;= 55) return 'text-yellow-600';
        if (cr &gt;= 45) return 'text-orange-600';
        return 'text-red-600';
      case 'recYards':
        return positive(100, 70, 40);
      case 'recTD':
        return positive(2, 1, 0);
      default:
        return 'text-gray-800';
    }
  };

  // Tooltip text to enrich condensed layout
  const getTooltip = (statId, value) =&gt; {
    if (statId === 'passCompAtt') {
      const a = player.passing?.attempts || 0;
      const c = player.passing?.completions || 0;
      const pct = a ? ((c / a) * 100).toFixed(1) : '0.0';
      return `Comp/Att: ${c}/${a} (${pct}%)`;
    }
    if (statId === 'recCatches') {
      const t = player.receiving?.targets || 0;
      const r = player.receiving?.receptions || 0;
      const pct = t ? ((r / t) * 100).toFixed(1) : '0.0';
      return `Rec/Tgt: ${r}/${t} (${pct}%)`;
    }
    if (statId === 'opponent') {
      return `${player.isHome ? 'Home vs ' : 'Away @ '}${player.opponent || ''}`;
    }
    if (statId === 'fantasyPoints') {
      return `Fantasy Points: ${value}`;
    }
    return `${statId}: ${value}`;
  };

  // Responsive sizing based on zoom level and number of stats
  const getTextSize = () =&gt; {
    if (selectedStats.length &gt; 6) {
      return zoomLevel === 'compact' ? 'text-[10px]' : 'text-xs';
    }
    switch (zoomLevel) {
      case 'compact': return 'text-xs';
      case 'expanded': return 'text-sm';
      default: return 'text-xs';
    }
  };

  const getPadding = () =&gt; {
    if (selectedStats.length &gt; 6) {
      return 'px-0.5 py-1';
    }
    switch (zoomLevel) {
      case 'compact': return 'px-1 py-1';
      case 'expanded': return 'px-2 py-1.5';
      default: return 'px-1 py-1';
    }
  };

  // For collapsed view, show only fantasy points
  if (selectedStats.length === 1 &amp;&amp; selectedStats[0] === 'fantasyPoints') {
    const fpValue = getStatValue('fantasyPoints');
    return (
      &lt;div className={`${getPadding()} text-center`}&gt;
        &lt;div className={`${getStatColor('fantasyPoints', fpValue)} font-mono font-bold ${getTextSize()}`}&gt;
          {fpValue}
        &lt;/div&gt;
      &lt;/div&gt;
    );
  }

  return (
    &lt;div className={`${getPadding()} w-full`}&gt;
      &lt;div 
        className={`grid gap-0.5 ${getTextSize()}`} 
        style={{ gridTemplateColumns: `repeat(${selectedStats.length}, 1fr)` }}
      &gt;
        {selectedStats.map((statId) =&gt; {
          const value = getStatValue(statId);
          const color = getStatColor(statId, value);
          const tip = getTooltip(statId, value);
          
          return (
            &lt;div key={statId} className="text-center stat-cell" title={tip}&gt;
              &lt;div className={`font-mono font-medium truncate ${color}`}&gt;{value}&lt;/div&gt;
            &lt;/div&gt;
          );
        })}
      &lt;/div&gt;
      
      {/* Additional context for expanded view with fewer stats */}
      {zoomLevel === 'expanded' &amp;&amp; selectedStats.length &lt;= 4 &amp;&amp; (
        &lt;div className="mt-0.5 text-xs text-gray-500 text-center"&gt;
          {player.opponent &amp;&amp; (
            &lt;span className="font-mono"&gt;
              {player.isHome ? 'vs' : '@'}{player.opponent}
              {player.gameResult &amp;&amp; (
                &lt;span className={`ml-1 ${player.gameResult.result === 'W' ? 'text-green-600' : 'text-red-600'}`}&gt;
                  {player.gameResult.result}
                &lt;/span&gt;
              )}
            &lt;/span&gt;
          )}
        &lt;/div&gt;
      )}
    &lt;/div&gt;
  );
};