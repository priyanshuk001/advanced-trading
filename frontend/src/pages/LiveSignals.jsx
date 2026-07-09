/**
 * Live Signals Page
 * Real-time 5-minute signal monitoring
 */

import React, { useState, useEffect } from 'react';
import { Radio, RefreshCw, Clock } from 'lucide-react';
import toast from 'react-hot-toast';

import DashboardHeader from '../components/dashboard/DashboardHeader';
import StatsCards from '../components/dashboard/StatsCards';
import SignalTable from '../components/signals/SignalTable';
import Card from '../components/common/Card';
import Button from '../components/common/Button';
import Spinner from '../components/common/Spinner';

import { patternAPI } from '../api/endpoints';

export default function LiveSignals() {
  const [signals, setSignals] = useState([]);
  const [loading, setLoading] = useState(false);
  const [lastUpdate, setLastUpdate] = useState(null);
  const [autoRefresh, setAutoRefresh] = useState(false);

  useEffect(() => {
    loadLiveSignals();
  }, []);

  // Auto-refresh every 5 minutes
  useEffect(() => {
    if (!autoRefresh) return;

    const interval = setInterval(() => {
      loadLiveSignals();
    }, 5 * 60 * 1000); // 5 minutes

    return () => clearInterval(interval);
  }, [autoRefresh]);

  const loadLiveSignals = async () => {
    try {
      setLoading(true);
      const response = await patternAPI.getLiveSignals();
      
      setSignals(response.data || []);
      setLastUpdate(new Date(response.timestamp));
      
      if (response.count > 0) {
        toast.success(`${response.count} live signals detected`);
      }
    } catch (error) {
      toast.error('Failed to load live signals');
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
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold text-dark-50 flex items-center gap-2">
              <Radio className="w-6 h-6 text-green-500 animate-pulse" />
              Live Signals (5-Minute)
            </h2>
            <p className="text-dark-400 text-sm mt-1">
              Real-time pattern detection • Last updated: {lastUpdate?.toLocaleTimeString('en-IN') || 'Never'}
            </p>
          </div>

          <div className="flex items-center gap-3">
            <label className="flex items-center gap-2 text-sm text-dark-300">
              <input
                type="checkbox"
                checked={autoRefresh}
                onChange={(e) => setAutoRefresh(e.target.checked)}
                className="w-4 h-4 rounded bg-dark-900 border-dark-700"
              />
              Auto-refresh (5min)
            </label>

            <Button
              variant="primary"
              onClick={loadLiveSignals}
              isLoading={loading}
            >
              <RefreshCw className="w-4 h-4 mr-2" />
              Refresh Now
            </Button>
          </div>
        </div>

        {/* Stats */}
        <StatsCards signals={signals} />

        {/* Signals */}
        <Card 
          title="Active Signals" 
          subtitle={`${signals.length} signals in last hour`}
        >
          {loading ? (
            <div className="flex items-center justify-center py-12">
              <Spinner size="lg" />
            </div>
          ) : (
            <SignalTable signals={signals} timeframe="5m" />
          )}
        </Card>

        {/* Info */}
        <div className="bg-blue-900/20 border border-blue-700/50 rounded-lg p-4 flex items-start gap-3">
          <Clock className="w-5 h-5 text-blue-400 flex-shrink-0 mt-0.5" />
          <div className="text-sm text-blue-200">
            <p className="font-medium mb-1">Live Signal Mode</p>
            <p className="text-blue-300/80">
              This page shows signals detected in the last hour (5-minute timeframe). 
              Signals require confirmation on the next candle before trading.
              Enable auto-refresh for continuous monitoring.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
