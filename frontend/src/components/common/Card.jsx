/**
 * Card Container Component
 */

import React from 'react';
import clsx from 'clsx';

export default function Card({ 
  children, 
  title, 
  subtitle,
  action,
  className = '',
  hover = false 
}) {
  return (
    <div
      className={clsx(
        'bg-dark-800 border border-dark-700 rounded-xl overflow-hidden',
        'transition-all duration-200',
        hover && 'hover:border-dark-600 hover:shadow-lg',
        className
      )}
    >
      {(title || action) && (
        <div className="px-6 py-4 border-b border-dark-700 flex items-center justify-between">
          <div>
            {title && (
              <h3 className="text-lg font-semibold text-dark-50">{title}</h3>
            )}
            {subtitle && (
              <p className="text-sm text-dark-400 mt-1">{subtitle}</p>
            )}
          </div>
          {action && <div>{action}</div>}
        </div>
      )}
      <div className="p-6">{children}</div>
    </div>
  );
}
