/**
 * Candlestick Chart with Pattern Highlighting
 * Uses lightweight-charts library
 */

import React, { useEffect, useRef } from 'react';
import { createChart } from 'lightweight-charts';
import { formatDate } from '../../utils/formatters';

export default function CandlestickChart({ 
  data = [], 
  signal = null,
  timeframe = '1d',
  height = 400 
}) {
  const chartContainerRef = useRef(null);
  const chartRef = useRef(null);
  const candleSeriesRef = useRef(null);
  const vwapSeriesRef = useRef(null);

  useEffect(() => {
    if (!chartContainerRef.current || !data.length) return;

    // Create chart
    const chart = createChart(chartContainerRef.current, {
      width: chartContainerRef.current.clientWidth,
      height: height,
      layout: {
        background: { color: '#0f172a' },
        textColor: '#94a3b8',
      },
      grid: {
        vertLines: { color: '#1e293b' },
        horzLines: { color: '#1e293b' },
      },
      crosshair: {
        mode: 1,
      },
      rightPriceScale: {
        borderColor: '#334155',
      },
      timeScale: {
        borderColor: '#334155',
        timeVisible: timeframe !== '1d',
        secondsVisible: false,
      },
    });

    chartRef.current = chart;

    // Add candlestick series
    const candleSeries = chart.addCandlestickSeries({
      upColor: '#10b981',
      downColor: '#ef4444',
      borderVisible: false,
      wickUpColor: '#10b981',
      wickDownColor: '#ef4444',
    });

    candleSeriesRef.current = candleSeries;

    // Format data for chart
    const formattedData = data.map(candle => ({
      time: timeframe === '1d' 
        ? candle.date.split(' ')[0]  // Daily: YYYY-MM-DD
        : Math.floor(new Date(candle.date).getTime() / 1000), // Intraday: timestamp
      open: parseFloat(candle.open),
      high: parseFloat(candle.high),
      low: parseFloat(candle.low),
      close: parseFloat(candle.close),
    }));

    candleSeries.setData(formattedData);

    // Add VWAP if intraday
    if (timeframe !== '1d' && data[0]?.vwap) {
      const vwapSeries = chart.addLineSeries({
        color: '#6366f1',
        lineWidth: 2,
        title: 'VWAP',
      });

      vwapSeriesRef.current = vwapSeries;

      const vwapData = data.map(candle => ({
        time: Math.floor(new Date(candle.date).getTime() / 1000),
        value: parseFloat(candle.vwap),
      }));

      vwapSeries.setData(vwapData);
    }

    // Add pattern marker if signal provided
    if (signal) {
      const markers = [];
      const signalTime = timeframe === '1d'
        ? signal.date.split(' ')[0]
        : Math.floor(new Date(signal.date).getTime() / 1000);

      markers.push({
        time: signalTime,
        position: signal.polarity === 'bullish' ? 'belowBar' : 'aboveBar',
        color: signal.polarity === 'bullish' ? '#10b981' : '#ef4444',
        shape: signal.polarity === 'bullish' ? 'arrowUp' : 'arrowDown',
        text: signal.pattern,
      });

      // Add entry marker if confirmed
      if (signal.entry_price && signal.confirmation_date) {
        const entryTime = timeframe === '1d'
          ? signal.confirmation_date.split(' ')[0]
          : Math.floor(new Date(signal.confirmation_date).getTime() / 1000);

        markers.push({
          time: entryTime,
          position: 'inBar',
          color: '#3b82f6',
          shape: 'circle',
          text: `Entry: ₹${signal.entry_price}`,
        });
      }

      candleSeries.setMarkers(markers);

      // Add stop loss and target lines if available
      if (signal.stop_loss) {
        const stopLossLine = candleSeries.createPriceLine({
          price: signal.stop_loss,
          color: '#ef4444',
          lineWidth: 2,
          lineStyle: 2, // Dashed
          axisLabelVisible: true,
          title: `SL: ₹${signal.stop_loss}`,
        });
      }

      if (signal.targets?.T1) {
        const targetLine = candleSeries.createPriceLine({
          price: signal.targets.T1,
          color: '#10b981',
          lineWidth: 2,
          lineStyle: 2,
          axisLabelVisible: true,
          title: `T1: ₹${signal.targets.T1}`,
        });
      }
    }

    // Fit content
    chart.timeScale().fitContent();

    // Handle resize
    const handleResize = () => {
      if (chartContainerRef.current) {
        chart.applyOptions({
          width: chartContainerRef.current.clientWidth,
        });
      }
    };

    window.addEventListener('resize', handleResize);

    return () => {
      window.removeEventListener('resize', handleResize);
      chart.remove();
    };
  }, [data, signal, timeframe, height]);

  return (
    <div className="relative">
      <div ref={chartContainerRef} className="rounded-lg overflow-hidden" />
      
      {/* Legend */}
      <div className="absolute top-4 left-4 bg-dark-900/80 backdrop-blur-sm rounded-lg px-3 py-2 text-sm">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 bg-bullish rounded" />
            <span className="text-dark-300">Bullish</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 bg-bearish rounded" />
            <span className="text-dark-300">Bearish</span>
          </div>
          {timeframe !== '1d' && (
            <div className="flex items-center gap-2">
              <div className="w-3 h-0.5 bg-neutral" />
              <span className="text-dark-300">VWAP</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
