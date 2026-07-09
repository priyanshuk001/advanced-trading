/**
 * API Endpoints
 * All backend API calls
 */

import apiClient from './client';

export const patternAPI = {
  // Data Management
  updateData: (timeframe = '1d', days = null) => {
    const params = { timeframe };
    if (days) params.days = days;
    return apiClient.get('/data/update', { params });
  },

  // Signal Detection
  detectSignals: (params = {}) => {
    const {
      timeframe = '1d',
      min_quality = 'B',
      confirmed_only = true,
    } = params;
    
    return apiClient.get('/signals/detect', {
      params: { timeframe, min_quality, confirmed_only },
    });
  },

  // Get All Signals
  getSignals: (filters = {}) => {
    return apiClient.get('/signals/detect', { params: filters });
  },

  // Live Signals (5m only)
  getLiveSignals: () => {
    return apiClient.get('/signals/live');
  },

  // Chart Data
  getChartData: (ticker, timeframe = '1d') => {
    return apiClient.get(`/chart/${ticker}`, {
      params: { timeframe },
    });
  },

  // Backtest
  backtestPattern: (pattern, timeframe = '1d') => {
    return apiClient.get(`/backtest/${pattern}`, {
      params: { timeframe },
    });
  },

  // Get All Patterns
  getAllPatterns: () => {
    return apiClient.get('/patterns/list');
  },
};

export default patternAPI;
