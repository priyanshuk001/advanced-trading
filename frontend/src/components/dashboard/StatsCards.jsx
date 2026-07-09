/**
 * Statistics Cards
 * Shows summary metrics
 */

import React from 'react';
import { TrendingUp, TrendingDown, Activity, Target } from 'lucide-react';
import Card from '../common/Card';

export default function StatsCards({ signals = [] }) {
  const stats = React.useMemo(() => {
    const total = signals.length;
    const bullish = signals.filter(s => s.polarity === 'bullish').length;
    const bearish = signals.filter(s => s.polarity === 'bearish').length;
    const highQuality = signals.filter(s => ['A', 'B'].includes(s.quality_grade)).length;
    const avgStrength = signals.length > 0
      ? (signals.reduce((sum, s) => sum + s.signal_strength, 0) / signals.length * 100)
      : 0;

    return { total, bullish, bearish, highQuality, avgStrength };
  }, [signals]);

  const cards = [
    {
      title: 'Total Signals',
      value: stats.total,
      icon: Activity,
      color: 'text-blue-400',
      bgColor: 'bg-blue-500/10',
    },
    {
      title: 'Bullish',
      value: stats.bullish,
      icon: TrendingUp,
      color: 'text-bullish',
      bgColor: 'bg-bullish/10',
    },
    {
      title: 'Bearish',
      value: stats.bearish,
      icon: TrendingDown,
      color: 'text-bearish',
      bgColor: 'bg-bearish/10',
    },
    {
      title: 'High Quality',
      value: stats.highQuality,
      subtitle: `${stats.total > 0 ? Math.round(stats.highQuality / stats.total * 100) : 0}% A/B Grade`,
      icon: Target,
      color: 'text-green-400',
      bgColor: 'bg-green-500/10',
    },
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      {cards.map((card, idx) => {
        const Icon = card.icon;
        return (
          <Card key={idx} className="animate-slide-up" hover>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-dark-400 text-sm font-medium">{card.title}</p>
                <p className="text-3xl font-bold text-dark-50 mt-2">{card.value}</p>
                {card.subtitle && (
                  <p className="text-dark-500 text-xs mt-1">{card.subtitle}</p>
                )}
              </div>
              <div className={`p-3 rounded-lg ${card.bgColor}`}>
                <Icon className={`w-8 h-8 ${card.color}`} />
              </div>
            </div>
          </Card>
        );
      })}
    </div>
  );
}
