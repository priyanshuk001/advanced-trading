/**
 * Dashboard Header
 */

import React from 'react';
import { TrendingUp, Github } from 'lucide-react';

export default function DashboardHeader() {
  return (
    <header className="bg-dark-900 border-b border-dark-800">
      <div className="max-w-7xl mx-auto px-4 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
              <TrendingUp className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-dark-50">
                Pattern Detection System
              </h1>
              <p className="text-sm text-dark-400">
                Multi-Timeframe Candlestick Analysis for Indian Markets
              </p>
            </div>
          </div>

          <div className="flex items-center gap-4">
            <a
              href="https://github.com"
              target="_blank"
              rel="noopener noreferrer"
              className="text-dark-400 hover:text-dark-200 transition-colors"
            >
              <Github className="w-5 h-5" />
            </a>
          </div>
        </div>
      </div>
    </header>
  );
}
