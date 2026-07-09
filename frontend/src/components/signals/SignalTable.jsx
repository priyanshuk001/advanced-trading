/**
 * Signal Table Component
 * Displays all detected signals
 */

import React, { useState } from 'react';
import { ArrowUpRight, ArrowDownRight, Eye, TrendingUp } from 'lucide-react';
import Badge from '../common/Badge';
import Button from '../common/Button';
import SignalDetails from './SignalDetails';
import { formatDate, formatPercent, formatPrice } from '../../utils/formatters';

export default function SignalTable({ signals = [], timeframe }) {
  const [selectedSignal, setSelectedSignal] = useState(null);
  const [sortConfig, setSortConfig] = useState({ key: 'date', direction: 'desc' });

  // Sorting
  const sortedSignals = React.useMemo(() => {
    const sorted = [...signals];
    sorted.sort((a, b) => {
      let aVal = a[sortConfig.key];
      let bVal = b[sortConfig.key];

      if (sortConfig.key === 'date') {
        aVal = new Date(aVal);
        bVal = new Date(bVal);
      }

      if (aVal < bVal) return sortConfig.direction === 'asc' ? -1 : 1;
      if (aVal > bVal) return sortConfig.direction === 'asc' ? 1 : -1;
      return 0;
    });
    return sorted;
  }, [signals, sortConfig]);

  const handleSort = (key) => {
    setSortConfig({
      key,
      direction: sortConfig.key === key && sortConfig.direction === 'asc' ? 'desc' : 'asc',
    });
  };

  if (signals.length === 0) {
    return (
      <div className="text-center py-12 text-dark-400">
        <TrendingUp className="w-16 h-16 mx-auto mb-4 opacity-50" />
        <p className="text-lg">No signals detected</p>
        <p className="text-sm mt-2">Try updating data or adjusting filters</p>
      </div>
    );
  }

  return (
    <>
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-dark-900 border-b border-dark-700">
            <tr>
              <th className="px-4 py-3 text-left text-xs font-medium text-dark-400 uppercase tracking-wider cursor-pointer hover:text-dark-200"
                  onClick={() => handleSort('ticker')}>
                Ticker
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-dark-400 uppercase tracking-wider cursor-pointer hover:text-dark-200"
                  onClick={() => handleSort('date')}>
                Date/Time
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-dark-400 uppercase tracking-wider">
                Pattern
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-dark-400 uppercase tracking-wider">
                Signal
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-dark-400 uppercase tracking-wider cursor-pointer hover:text-dark-200"
                  onClick={() => handleSort('quality_grade')}>
                Quality
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-dark-400 uppercase tracking-wider cursor-pointer hover:text-dark-200"
                  onClick={() => handleSort('signal_strength')}>
                Strength
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-dark-400 uppercase tracking-wider">
                Entry
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-dark-400 uppercase tracking-wider">
                Status
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-dark-400 uppercase tracking-wider">
                Action
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-dark-800">
            {sortedSignals.map((signal, idx) => (
              <tr
                key={`${signal.ticker}-${signal.date}-${idx}`}
                className="hover:bg-dark-800/50 transition-colors"
              >
                <td className="px-4 py-4 whitespace-nowrap">
                  <div className="font-semibold text-dark-100">{signal.ticker}</div>
                </td>
                <td className="px-4 py-4 whitespace-nowrap text-sm text-dark-300">
                  {formatDate(signal.date, timeframe)}
                </td>
                <td className="px-4 py-4 whitespace-nowrap">
                  <div className="text-sm text-dark-200">{signal.pattern}</div>
                </td>
                <td className="px-4 py-4 whitespace-nowrap">
                  <Badge variant={signal.polarity}>
                    {signal.polarity === 'bullish' ? (
                      <ArrowUpRight className="w-3 h-3 mr-1 inline" />
                    ) : (
                      <ArrowDownRight className="w-3 h-3 mr-1 inline" />
                    )}
                    {signal.polarity.toUpperCase()}
                  </Badge>
                </td>
                <td className="px-4 py-4 whitespace-nowrap">
                  <Badge variant={signal.quality_grade}>
                    Grade {signal.quality_grade}
                  </Badge>
                </td>
                <td className="px-4 py-4 whitespace-nowrap">
                  <div className="flex items-center">
                    <div className="w-16 bg-dark-700 rounded-full h-2 mr-2">
                      <div
                        className="bg-blue-500 h-2 rounded-full"
                        style={{ width: `${signal.signal_strength * 100}%` }}
                      />
                    </div>
                    <span className="text-sm text-dark-300">
                      {formatPercent(signal.signal_strength)}
                    </span>
                  </div>
                </td>
                <td className="px-4 py-4 whitespace-nowrap text-sm text-dark-300">
                  {signal.entry_price ? formatPrice(signal.entry_price) : '-'}
                </td>
                <td className="px-4 py-4 whitespace-nowrap">
                  <Badge variant={signal.status || 'pending'}>
                    {signal.status || 'Pending'}
                  </Badge>
                </td>
                <td className="px-4 py-4 whitespace-nowrap">
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => setSelectedSignal(signal)}
                  >
                    <Eye className="w-4 h-4 mr-1" />
                    View
                  </Button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Signal Details Modal */}
      {selectedSignal && (
        <SignalDetails
          signal={selectedSignal}
          timeframe={timeframe}
          onClose={() => setSelectedSignal(null)}
        />
      )}
    </>
  );
}
