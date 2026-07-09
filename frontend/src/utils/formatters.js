/**
 * Formatting Utilities
 */

export function formatPrice(price) {
  if (!price) return '-';
  return `₹${parseFloat(price).toFixed(2)}`;
}

export function formatPercent(value, decimals = 0) {
  if (value === null || value === undefined) return '-';
  return `${(parseFloat(value) * 100).toFixed(decimals)}%`;
}

export function formatDate(dateStr, timeframe = '1d') {
  if (!dateStr) return '-';
  
  const date = new Date(dateStr);
  
  if (timeframe === '1d') {
    // Daily: Show just date
    return date.toLocaleDateString('en-IN', {
      day: '2-digit',
      month: 'short',
      year: 'numeric',
    });
  } else {
    // Intraday: Show date and time
    return date.toLocaleString('en-IN', {
      day: '2-digit',
      month: 'short',
      hour: '2-digit',
      minute: '2-digit',
    });
  }
}

export function formatNumber(num, decimals = 0) {
  if (!num) return '0';
  return parseFloat(num).toFixed(decimals);
}

export function formatLargeNumber(num) {
  if (!num) return '0';
  
  if (num >= 10000000) {
    return `${(num / 10000000).toFixed(2)}Cr`;
  } else if (num >= 100000) {
    return `${(num / 100000).toFixed(2)}L`;
  } else if (num >= 1000) {
    return `${(num / 1000).toFixed(2)}K`;
  }
  
  return num.toString();
}
