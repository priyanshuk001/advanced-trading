/**
 * Backtest Page
 * Pattern performance analysis
 */

import React, { useState } from 'react';
import { BarChart3, TrendingUp, Target } from 'lucide-react';
import toast from 'react-hot-toast';

import DashboardHeader from '../components/dashboard/DashboardHeader';
import Card from '../components/common/Card';
import Button from '../components/common/Button';
import Spinner from '../components/common/Spinner';

import { patternAPI } from '../api/endpoints';
import { formatPercent, formatPrice } from '../utils/formatters';

const PATTERNS = [
  'Hammer', 'Shooting Star', 'Bullish Engulfing', 'Bearish Engulfing',
  'Morning Star', 'Evening Star', 'Piercing Line', 'Dark Cloud Cover',
  'Doji', 'Bullish Harami', 'Bearish Harami'
];

export default function Backtest() {
  const [selectedPattern, setSelectedPattern] = useState('Hammer');
  const [timeframe, setTimeframe] = useState('1d');
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);

  const runBacktest = async () => {
    try {
      setLoading(true);
      const data = await patternAPI.backtestPattern(selectedPattern, timeframe);
      
      setResults(data);
      toast.success('Backtest completed');
    } catch (error) {
      toast.error('Backtest failed');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-dark-950">
      <DashboardHeader />

      <div className="max-w-7xl mx-auto px-4 py-8 space-y-6">
        {/* Header */}
        <div>
          <h2 className="text-2xl font-bold text-dark-50 flex items-center gap-2">
            <BarChart3 className="w-6 h-6 text-blue-500" />
            Pattern Backtesting
          </h2>
          <p className="text-dark-400 text-sm mt-1">
            Analyze historical performance of candlestick patterns
          </p>
        </div>

        {/* Controls */}
        <Card title="Backtest Configuration">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-dark-300 mb-2">
                Pattern
              </label>
              <select
                value={selectedPattern}
                onChange={(e) => setSelectedPattern(e.target.value)}
                className="w-full bg-dark-900 border border-dark-700 rounded-lg px-3 py-2 text-dark-100"
              >
                {PATTERNS.map(pattern => (
                  <option key={pattern} value={pattern}>{pattern}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-dark-300 mb-2">
                Timeframe
              </label>
              <select
                value={timeframe}
                onChange={(e) => setTimeframe(e.target.value)}
                className="w-full bg-dark-900 border border-dark-700 rounded-lg px-3 py-2 text-dark-100"
              >
                <option value="1d">Daily</option>
                <option value="5m">5 Minute</option>
              </select>
            </div>

            <div className="flex items-end">
              <Button
                variant="primary"
                onClick={runBacktest}
                isLoading={loading}
                className="w-full"
              >
                Run Backtest
              </Button>
            </div>
          </div>
        </Card>

        {/* Results */}
        {loading ? (
          <Card>
            <div className="flex items-center justify-center py-12">
              <Spinner size="lg" />
            </div>
          </Card>
        ) : results ? (
          <>
            {/* Summary Stats */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <StatCard
                label="Win Rate"
                value={formatPercent(results.win_rate / 100)}
                icon={Target}
                color="text-green-400"
              />
              <StatCard
                label="Profit Factor"
                value={results.profit_factor?.toFixed(2) || '-'}
                icon={TrendingUp}
                color="text-blue-400"
              />
              <StatCard
                label="Total Trades"
                value={results.total_trades}
                icon={BarChart3}
                color="text-purple-400"
              />
              <StatCard
                label="Expectancy"
                value={formatPrice(results.expectancy)}
                icon={Target}
                color="text-yellow-400"
              />
            </div>

            {/* Detailed Metrics */}
            <Card title="Performance Metrics">
              <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                <MetricRow label="Total P&L" value={formatPrice(results.total_pnl)} />
                <MetricRow label="Total Return" value={formatPercent(results.total_return_pct / 100)} />
                <MetricRow label="Winning Trades" value={results.winning_trades} />
                <MetricRow label="Losing Trades" value={results.losing_trades} />
                <MetricRow label="Avg Win" value={formatPrice(results.avg_win)} />
                <MetricRow label="Avg Loss" value={formatPrice(results.avg_loss)} />
                <MetricRow label="Max Drawdown" value={formatPercent(Math.abs(results.max_drawdown_pct) / 100)} />
                <MetricRow label="Sharpe Ratio" value={results.sharpe_ratio?.toFixed(2)} />
                <MetricRow label="Final Capital" value={formatPrice(results.final_capital)} />
              </div>
            </Card>
          </>
        ) : (
          <Card>
            <div className="text-center py-12 text-dark-400">
              <BarChart3 className="w-16 h-16 mx-auto mb-4 opacity-50" />
              <p className="text-lg">No backtest results yet</p>
              <p className="text-sm mt-2">Select a pattern and run backtest</p>
            </div>
          </Card>
        )}
      </div>
    </div>
  );
}

function StatCard({ label, value, icon: Icon, color }) {
  return (
    <Card hover>
      <div className="flex items-center justify-between">
        <div>
          <p className="text-dark-400 text-sm">{label}</p>
          <p className={`text-2xl font-bold mt-1 ${color}`}>{value}</p>
        </div>
        <Icon className={`w-8 h-8 ${color} opacity-50`} />
      </div>
    </Card>
  );
}

function MetricRow({ label, value }) {
  return (
    <div className="border-b border-dark-800 pb-2">
      <div className="text-dark-400 text-sm">{label}</div>
      <div className="text-dark-100 font-semibold mt-1">{value}</div>
    </div>
  );
}
