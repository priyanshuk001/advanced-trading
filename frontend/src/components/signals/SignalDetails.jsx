/**
 * Signal Details Modal
 * Shows complete signal information with chart
 */

import React, { useState, useEffect } from 'react';
import { X, TrendingUp, Target, Shield, Clock, CheckCircle } from 'lucide-react';
import Modal from '../common/Modal';
import Badge from '../common/Badge';
import CandlestickChart from '../charts/CandlestickChart';
import { patternAPI } from '../../api/endpoints';
import { formatPrice, formatPercent, formatDate } from '../../utils/formatters';

export default function SignalDetails({ signal, timeframe, onClose }) {
  const [chartData, setChartData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchChartData = async () => {
      try {
        setLoading(true);
        const data = await patternAPI.getChartData(signal.ticker, timeframe);
        setChartData(data.data || []);
      } catch (error) {
        console.error('Failed to load chart data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchChartData();
  }, [signal.ticker, timeframe]);

  return (
    <Modal onClose={onClose} size="xl">
      <div className="bg-dark-800 rounded-xl overflow-hidden">
        {/* Header */}
        <div className="px-6 py-4 border-b border-dark-700 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <h2 className="text-2xl font-bold text-dark-50">{signal.ticker}</h2>
            <Badge variant={signal.polarity}>{signal.polarity.toUpperCase()}</Badge>
            <Badge variant={signal.quality_grade}>Grade {signal.quality_grade}</Badge>
          </div>
          <button
            onClick={onClose}
            className="text-dark-400 hover:text-dark-200 transition-colors"
          >
            <X className="w-6 h-6" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 space-y-6">
          {/* Pattern Info */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <InfoCard
              icon={TrendingUp}
              label="Pattern"
              value={signal.pattern}
            />
            <InfoCard
              icon={Clock}
              label="Detected"
              value={formatDate(signal.date, timeframe)}
            />
            <InfoCard
              icon={CheckCircle}
              label="Strength"
              value={formatPercent(signal.signal_strength)}
            />
            <InfoCard
              icon={Shield}
              label="Status"
              value={signal.status || 'Pending'}
              valueColor={signal.status === 'confirmed' ? 'text-bullish' : 'text-yellow-400'}
            />
          </div>

          {/* Chart */}
          <div className="bg-dark-900 rounded-lg p-4">
            <h3 className="text-lg font-semibold text-dark-50 mb-4">Price Chart</h3>
            {loading ? (
              <div className="h-96 flex items-center justify-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500" />
              </div>
            ) : (
              <CandlestickChart
                data={chartData}
                signal={signal}
                timeframe={timeframe}
                height={400}
              />
            )}
          </div>

          {/* Trade Setup */}
          {signal.entry_price && (
            <div className="bg-dark-900 rounded-lg p-4">
              <h3 className="text-lg font-semibold text-dark-50 mb-4">Trade Setup</h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <TradeLevel
                  label="Entry Price"
                  value={formatPrice(signal.entry_price)}
                  color="text-blue-400"
                />
                <TradeLevel
                  label="Stop Loss"
                  value={formatPrice(signal.stop_loss)}
                  color="text-bearish"
                />
                <TradeLevel
                  label="Target (T1)"
                  value={formatPrice(signal.targets?.T1)}
                  color="text-bullish"
                />
              </div>

              {/* Risk/Reward */}
              {signal.entry_price && signal.stop_loss && signal.targets?.T1 && (
                <div className="mt-4 p-4 bg-dark-800 rounded-lg">
                  <div className="flex items-center justify-between">
                    <span className="text-dark-400">Risk/Reward Ratio:</span>
                    <span className="text-dark-100 font-semibold">
                      {calculateRR(signal.entry_price, signal.stop_loss, signal.targets.T1)}
                    </span>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Confirmations */}
          <div className="bg-dark-900 rounded-lg p-4">
            <h3 className="text-lg font-semibold text-dark-50 mb-4">Confirmations</h3>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
              {Object.entries(signal.confirmations || {}).map(([key, value]) => (
                <div
                  key={key}
                  className="flex items-center gap-2 text-sm"
                >
                  <div className={`w-2 h-2 rounded-full ${value ? 'bg-bullish' : 'bg-bearish'}`} />
                  <span className="text-dark-300 capitalize">
                    {key.replace(/_/g, ' ')}
                  </span>
                </div>
              ))}
            </div>
          </div>

          {/* Historical Stats */}
          {signal.historical_stats && (
            <div className="bg-dark-900 rounded-lg p-4">
              <h3 className="text-lg font-semibold text-dark-50 mb-4">Historical Performance</h3>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <StatItem
                  label="Win Rate"
                  value={formatPercent(signal.historical_stats.win_rate)}
                />
                <StatItem
                  label="Avg Return"
                  value={formatPercent(signal.historical_stats.avg_return)}
                />
                <StatItem
                  label="Sample Size"
                  value={signal.historical_stats.sample_size}
                />
                <StatItem
                  label="Expectancy"
                  value={formatPercent(signal.historical_stats.expectancy || 0)}
                />
              </div>
            </div>
          )}
        </div>
      </div>
    </Modal>
  );
}

// Helper Components
function InfoCard({ icon: Icon, label, value, valueColor = 'text-dark-100' }) {
  return (
    <div className="bg-dark-900 rounded-lg p-4">
      <div className="flex items-center gap-2 text-dark-400 text-sm mb-1">
        <Icon className="w-4 h-4" />
        {label}
      </div>
      <div className={`text-lg font-semibold ${valueColor}`}>{value}</div>
    </div>
  );
}

function TradeLevel({ label, value, color }) {
  return (
    <div className="text-center">
      <div className="text-dark-400 text-sm mb-1">{label}</div>
      <div className={`text-2xl font-bold ${color}`}>{value}</div>
    </div>
  );
}

function StatItem({ label, value }) {
  return (
    <div>
      <div className="text-dark-400 text-sm">{label}</div>
      <div className="text-dark-100 font-semibold mt-1">{value}</div>
    </div>
  );
}

function calculateRR(entry, stopLoss, target) {
  const risk = Math.abs(entry - stopLoss);
  const reward = Math.abs(target - entry);
  const ratio = reward / risk;
  return `1:${ratio.toFixed(2)}`;
}
