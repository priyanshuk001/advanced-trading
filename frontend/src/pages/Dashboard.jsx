/**
 * Main Dashboard Page
 * Pattern detection hub
 */

import React, { useState, useEffect } from 'react';
import { RefreshCw, Download, AlertCircle } from 'lucide-react';
import toast from 'react-hot-toast';

import DashboardHeader from '../components/dashboard/DashboardHeader';
import TimeframeSelector from '../components/dashboard/TimeframeSelector';
import StatsCards from '../components/dashboard/StatsCards';
import FilterPanel from '../components/dashboard/FilterPanel';
import SignalTable from '../components/signals/SignalTable';
import Card from '../components/common/Card';
import Button from '../components/common/Button';

import { patternAPI } from '../api/endpoints';

export default function Dashboard() {
  const [timeframe, setTimeframe] = useState('1d');
  const [signals, setSignals] = useState([]);
  const [loading, setLoading] = useState(false);
  const [updating, setUpdating] = useState(false);
  const [filters, setFilters] = useState({
    pattern: 'all',
    polarity: 'all',
    min_quality: 'B',
    confirmed_only: true,
  });

  // Load signals on mount and timeframe change
  useEffect(() => {
    loadSignals();
  }, [timeframe]);

  const loadSignals = async () => {
    try {
      setLoading(true);
      const params = {
        timeframe,
        ...filters,
      };
      
      const response = await patternAPI.detectSignals(params);
      setSignals(response.signals || []);
      
      toast.success(`Found ${response.total_signals || 0} signals`);
    } catch (error) {
      toast.error('Failed to load signals');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateData = async () => {
    try {
      setUpdating(true);
      toast.loading('Fetching latest data...');
      
      const days = timeframe === '1d' ? 60 : 5;
      await patternAPI.updateData(timeframe, days);
      
      toast.dismiss();
      toast.success('Data updated successfully!');
      
      // Reload signals
      await loadSignals();
    } catch (error) {
      toast.dismiss();
      toast.error('Failed to update data');
      console.error(error);
    } finally {
      setUpdating(false);
    }
  };

  const handleFilterChange = (newFilters) => {
    setFilters(newFilters);
  };

  const handleApplyFilters = () => {
    loadSignals();
  };

  const handleResetFilters = () => {
    setFilters({
      pattern: 'all',
      polarity: 'all',
      min_quality: 'B',
      confirmed_only: true,
    });
  };

  const filteredSignals = React.useMemo(() => {
    let filtered = signals;

    if (filters.pattern && filters.pattern !== 'all') {
      filtered = filtered.filter(s => s.pattern === filters.pattern);
    }

    if (filters.polarity && filters.polarity !== 'all') {
      filtered = filtered.filter(s => s.polarity === filters.polarity);
    }

    return filtered;
  }, [signals, filters]);

  return (
    <div className="min-h-screen bg-dark-950">
      {/* Header */}
      <DashboardHeader />

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 py-8 space-y-6">
        {/* Controls */}
        <div className="flex items-center justify-between">
          <TimeframeSelector
            selected={timeframe}
            onChange={setTimeframe}
          />

          <div className="flex items-center gap-3">
            <Button
              variant="outline"
              onClick={handleApplyFilters}
              isLoading={loading}
            >
              <RefreshCw className="w-4 h-4 mr-2" />
              Refresh Signals
            </Button>
            
            <Button
              variant="primary"
              onClick={handleUpdateData}
              isLoading={updating}
            >
              <Download className="w-4 h-4 mr-2" />
              Update Data
            </Button>
          </div>
        </div>

        {/* Stats */}
        <StatsCards signals={filteredSignals} />

        {/* Main Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Filters */}
          <div className="lg:col-span-1">
            <FilterPanel
              filters={filters}
              onChange={handleFilterChange}
              onReset={handleResetFilters}
            />
          </div>

          {/* Signals Table */}
          <div className="lg:col-span-3">
            <Card title="Detected Signals" subtitle={`${filteredSignals.length} signals found`}>
              {loading ? (
                <div className="flex items-center justify-center py-12">
                  <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500" />
                </div>
              ) : (
                <SignalTable signals={filteredSignals} timeframe={timeframe} />
              )}
            </Card>
          </div>
        </div>

        {/* Info Banner */}
        <div className="bg-blue-900/20 border border-blue-700/50 rounded-lg p-4 flex items-start gap-3">
          <AlertCircle className="w-5 h-5 text-blue-400 flex-shrink-0 mt-0.5" />
          <div className="text-sm text-blue-200">
            <p className="font-medium mb-1">Trading Disclaimer</p>
            <p className="text-blue-300/80">
              Pattern signals are for educational purposes only. Always confirm patterns manually 
              and use proper risk management. Past performance does not guarantee future results.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
