"""
Performance Metrics Calculator
Sharpe, Expectancy, Drawdown, etc.
"""

import pandas as pd
import numpy as np
from typing import List, Dict


class PerformanceMetrics:
    """Calculate trading performance metrics"""
    
    def calculate_metrics(
        self,
        trades: List[Dict],
        equity_curve: List[float],
        initial_capital: float
    ) -> Dict:
        """
        Calculate comprehensive performance metrics
        
        Args:
            trades: List of executed trades
            equity_curve: Equity values over time
            initial_capital: Starting capital
            
        Returns:
            Dict with all metrics
        """
        if not trades:
            return {'error': 'No trades executed'}
        
        df_trades = pd.DataFrame(trades)
        
        # Basic metrics
        total_trades = len(trades)
        winning_trades = df_trades[df_trades['win'] == True]
        losing_trades = df_trades[df_trades['win'] == False]
        
        win_count = len(winning_trades)
        loss_count = len(losing_trades)
        win_rate = win_count / total_trades if total_trades > 0 else 0
        
        # P&L metrics
        total_pnl = df_trades['pnl'].sum()
        avg_win = winning_trades['pnl'].mean() if win_count > 0 else 0
        avg_loss = losing_trades['pnl'].mean() if loss_count > 0 else 0
        
        # Expectancy
        if loss_count > 0:
            expectancy = (win_rate * avg_win) + ((1 - win_rate) * avg_loss)
        else:
            expectancy = avg_win
        
        # Profit factor
        gross_profit = winning_trades['pnl'].sum() if win_count > 0 else 0
        gross_loss = abs(losing_trades['pnl'].sum()) if loss_count > 0 else 1
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0
        
        # Returns
        total_return_pct = ((equity_curve[-1] - initial_capital) / initial_capital) * 100
        
        # Drawdown
        equity_series = pd.Series(equity_curve)
        running_max = equity_series.expanding().max()
        drawdown = (equity_series - running_max) / running_max
        max_drawdown_pct = drawdown.min() * 100
        
        # Sharpe ratio (simplified, assuming daily trades)
        returns = df_trades['return_pct'].values
        if len(returns) > 1:
            sharpe = (returns.mean() / returns.std()) * np.sqrt(252) if returns.std() > 0 else 0
        else:
            sharpe = 0
        
        # Pattern breakdown
        pattern_stats = df_trades.groupby('pattern').agg({
            'win': 'sum',
            'pnl': 'sum',
            'return_pct': 'mean'
        }).to_dict('index')
        
        return {
            'total_trades': total_trades,
            'winning_trades': win_count,
            'losing_trades': loss_count,
            'win_rate': round(win_rate * 100, 2),
            'total_pnl': round(total_pnl, 2),
            'total_return_pct': round(total_return_pct, 2),
            'avg_win': round(avg_win, 2),
            'avg_loss': round(avg_loss, 2),
            'expectancy': round(expectancy, 2),
            'profit_factor': round(profit_factor, 2),
            'max_drawdown_pct': round(max_drawdown_pct, 2),
            'sharpe_ratio': round(sharpe, 2),
            'final_capital': round(equity_curve[-1], 2),
            'pattern_breakdown': pattern_stats
        }
