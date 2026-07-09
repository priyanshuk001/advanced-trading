/**
 * Filter Panel
 * Filter signals by pattern, polarity, quality
 */

import React from 'react';
import { Filter, X } from 'lucide-react';
import Button from '../common/Button';
import Badge from '../common/Badge';
import clsx from 'clsx';

export default function FilterPanel({ filters, onChange, onReset }) {
  const patterns = [
    'Hammer', 'Inverted Hammer', 'Shooting Star', 'Hanging Man',
    'Bullish Engulfing', 'Bearish Engulfing', 'Morning Star', 'Evening Star',
    'Piercing Line', 'Dark Cloud Cover', 'Doji', 'Bullish Harami', 'Bearish Harami'
  ];

  const qualities = ['A', 'B', 'C', 'D'];
  const polarities = ['bullish', 'bearish', 'neutral'];

  const handleFilterChange = (key, value) => {
    onChange({ ...filters, [key]: value });
  };

  const activeFilterCount = Object.values(filters).filter(v => v && v !== 'all').length;

  return (
    <div className="bg-dark-800 border border-dark-700 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-2">
          <Filter className="w-5 h-5 text-dark-400" />
          <h3 className="text-lg font-semibold text-dark-50">Filters</h3>
          {activeFilterCount > 0 && (
            <Badge variant="default">{activeFilterCount} active</Badge>
          )}
        </div>
        {activeFilterCount > 0 && (
          <Button variant="ghost" size="sm" onClick={onReset}>
            <X className="w-4 h-4 mr-1" />
            Clear All
          </Button>
        )}
      </div>

      <div className="space-y-6">
        {/* Pattern Filter */}
        <div>
          <label className="block text-sm font-medium text-dark-300 mb-2">
            Pattern
          </label>
          <select
            value={filters.pattern || 'all'}
            onChange={(e) => handleFilterChange('pattern', e.target.value)}
            className="w-full bg-dark-900 border border-dark-700 rounded-lg px-3 py-2 text-dark-100 focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="all">All Patterns</option>
            {patterns.map(pattern => (
              <option key={pattern} value={pattern}>{pattern}</option>
            ))}
          </select>
        </div>

        {/* Polarity Filter */}
        <div>
          <label className="block text-sm font-medium text-dark-300 mb-2">
            Signal Direction
          </label>
          <div className="flex gap-2">
            {polarities.map(polarity => (
              <button
                key={polarity}
                onClick={() => handleFilterChange('polarity', 
                  filters.polarity === polarity ? 'all' : polarity
                )}
                className={clsx(
                  'flex-1 px-4 py-2 rounded-lg text-sm font-medium transition-all',
                  filters.polarity === polarity
                    ? 'bg-blue-600 text-white'
                    : 'bg-dark-900 text-dark-300 hover:bg-dark-700'
                )}
              >
                {polarity === 'bullish' ? '↑ Bullish' : polarity === 'bearish' ? '↓ Bearish' : '→ Neutral'}
              </button>
            ))}
          </div>
        </div>

        {/* Quality Filter */}
        <div>
          <label className="block text-sm font-medium text-dark-300 mb-2">
            Minimum Quality
          </label>
          <div className="grid grid-cols-4 gap-2">
            {qualities.map(quality => (
              <button
                key={quality}
                onClick={() => handleFilterChange('min_quality', quality)}
                className={clsx(
                  'px-4 py-2 rounded-lg text-sm font-medium transition-all',
                  filters.min_quality === quality
                    ? 'bg-blue-600 text-white'
                    : 'bg-dark-900 text-dark-300 hover:bg-dark-700'
                )}
              >
                {quality}
              </button>
            ))}
          </div>
        </div>

        {/* Confirmed Only */}
        <div className="flex items-center justify-between">
          <label className="text-sm font-medium text-dark-300">
            Confirmed Signals Only
          </label>
          <input
            type="checkbox"
            checked={filters.confirmed_only !== false}
            onChange={(e) => handleFilterChange('confirmed_only', e.target.checked)}
            className="w-5 h-5 rounded bg-dark-900 border-dark-700 text-blue-600 focus:ring-2 focus:ring-blue-500"
          />
        </div>
      </div>
    </div>
  );
}
