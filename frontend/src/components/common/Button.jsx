/**
 * Reusable Button Component
 */

import React from 'react';
import clsx from 'clsx';

const variants = {
  primary: 'bg-blue-600 hover:bg-blue-700 text-white',
  success: 'bg-bullish hover:bg-bullish-dark text-white',
  danger: 'bg-bearish hover:bg-bearish-dark text-white',
  outline: 'border-2 border-dark-600 hover:bg-dark-700 text-dark-200',
  ghost: 'hover:bg-dark-800 text-dark-300',
};

const sizes = {
  sm: 'px-3 py-1.5 text-sm',
  md: 'px-4 py-2 text-base',
  lg: 'px-6 py-3 text-lg',
};

export default function Button({
  children,
  variant = 'primary',
  size = 'md',
  isLoading = false,
  disabled = false,
  className = '',
  onClick,
  ...props
}) {
  return (
    <button
      onClick={onClick}
      disabled={disabled || isLoading}
      className={clsx(
        'rounded-lg font-medium transition-all duration-200',
        'focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-dark-900',
        'disabled:opacity-50 disabled:cursor-not-allowed',
        variants[variant],
        sizes[size],
        className
      )}
      {...props}
    >
      {isLoading ? (
        <span className="flex items-center gap-2">
          <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
            <circle
              className="opacity-25"
              cx="12"
              cy="12"
              r="10"
              stroke="currentColor"
              strokeWidth="4"
              fill="none"
            />
            <path
              className="opacity-75"
              fill="currentColor"
              d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
            />
          </svg>
          Loading...
        </span>
      ) : (
        children
      )}
    </button>
  );
}
