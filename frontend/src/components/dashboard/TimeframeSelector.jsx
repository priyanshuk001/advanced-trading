/**
 * Timeframe Selector Component
 * Toggle between Daily and 5-minute
 */

import React from 'react';
import clsx from 'clsx';
import { Clock, Calendar } from 'lucide-react';

const timeframes = [
  { value: '1d', label: 'Daily', icon: Calendar, desc: 'Swing Trading' },
  { value: '5m', label: '5 Min', icon: Clock, desc: 'Intraday' },
];

export default function TimeframeSelector({ selected, onChange }) {
  return (
    <div className="flex gap-2 bg-dark-900 p-1 rounded-lg">
      {timeframes.map((tf) => {
        const Icon = tf.icon;
        const isSelected = selected === tf.value;
        
        return (
          <button
            key={tf.value}
            onClick={() => onChange(tf.value)}
            className={clsx(
              'flex items-center gap-2 px-4 py-2 rounded-md transition-all duration-200',
              'focus:outline-none focus:ring-2 focus:ring-blue-500',
              isSelected
                ? 'bg-blue-600 text-white shadow-lg'
                : 'text-dark-400 hover:text-dark-200 hover:bg-dark-800'
            )}
          >
            <Icon className="w-4 h-4" />
            <div className="text-left">
              <div className="font-medium text-sm">{tf.label}</div>
              <div className="text-xs opacity-70">{tf.desc}</div>
            </div>
          </button>
        );
      })}
    </div>
  );
}
