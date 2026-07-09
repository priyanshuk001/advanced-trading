/**
 * Badge Component
 * For quality grades, polarities, etc.
 */

import React from 'react';
import clsx from 'clsx';

const variants = {
  // Quality grades
  A: 'bg-green-500/20 text-green-400 border-green-500/50',
  B: 'bg-blue-500/20 text-blue-400 border-blue-500/50',
  C: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/50',
  D: 'bg-red-500/20 text-red-400 border-red-500/50',
  
  // Polarity
  bullish: 'bg-bullish/20 text-bullish border-bullish/50',
  bearish: 'bg-bearish/20 text-bearish border-bearish/50',
  neutral: 'bg-neutral/20 text-neutral border-neutral/50',
  
  // Status
  confirmed: 'bg-green-500/20 text-green-400 border-green-500/50',
  pending: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/50',
  rejected: 'bg-red-500/20 text-red-400 border-red-500/50',
  
  // Default
  default: 'bg-dark-700 text-dark-300 border-dark-600',
};

export default function Badge({ children, variant = 'default', className = '' }) {
  return (
    <span
      className={clsx(
        'inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border',
        variants[variant] || variants.default,
        className
      )}
    >
      {children}
    </span>
  );
}
