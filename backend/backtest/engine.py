"""
Backtesting Engine
Realistic simulation with slippage and costs
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime

from core.enums import Timeframe, SignalPolarity
from core.config import MarketConfig
from backtest.database import PatternDatabase
from backtest.metrics import PerformanceMetrics


class BacktestEngine:
    """
    Backtest pattern signals with realistic execution
    """
    
    def __init__(self, initial_capital: float = 100000):
        """
        Args:
            initial_capital: Starting capital in INR
        """
        self.initial_capital = initial_capital
        self.db = PatternDatabase()
        self.metrics = PerformanceMetrics()
    
    def run_backtest(
        self,
        signals: List[Dict],
        df_dict: Dict[str, pd.DataFrame],
        timeframe: Timeframe
    ) -> Dict:
        """
        Run backtest on list of signals
        
        Args:
            signals: List of confirmed signals
            df_dict: Dict of {ticker: dataframe}
            timeframe: Trading timeframe
            
        Returns:
            Backtest results dictionary
        """
        trades = []
        equity_curve = [self.initial_capital]
        current_capital = self.initial_capital
        
        for signal in signals:
            ticker = signal['ticker']
            
            if ticker not in df_dict:
                continue
            
            df = df_dict[ticker]
            
            # Execute trade
            trade_result = self._execute_trade(signal, df, current_capital, timeframe)
            
            if trade_result:
                trades.append(trade_result)
                
                # Update capital
                pnl = trade_result['pnl']
                current_capital += pnl
                equity_curve.append(current_capital)
                
                # Store in database
                self.db.insert_signal(trade_result)
        
        # Calculate metrics
        results = self.metrics.calculate_metrics(
            trades=trades,
            equity_curve=equity_curve,
            initial_capital=self.initial_capital
        )
        
        results['timeframe'] = timeframe.value
        results['total_signals'] = len(signals)
        results['total_trades'] = len(trades)
        
        return results
    
    def _execute_trade(
        self,
        signal: Dict,
        df: pd.DataFrame,
        capital: float,
        timeframe: Timeframe
    ) -> Optional[Dict]:
        """
        Simulate trade execution
        
        Args:
            signal: Confirmed signal
            df: Price dataframe
            capital: Available capital
            timeframe: Trading timeframe
            
        Returns:
            Trade result dict or None
        """
        # Find entry candle
        entry_date = pd.to_datetime(signal.get('confirmation_date') or signal['date'])
        entry_idx = df[df['date'] >= entry_date].index
        
        if len(entry_idx) == 0:
            return None
        
        entry_idx = entry_idx[0]
        
        if entry_idx >= len(df) - 1:
            return None  # No room for exit
        
        # Entry price with slippage
        entry_price = signal.get('entry_price', df.iloc[entry_idx]['open'])
        entry_price = self._apply_slippage(
            entry_price,
            signal['polarity'],
            'entry'
        )
        
        # Position size (2% of capital max)
        position_value = capital * MarketConfig.MAX_POSITION_SIZE
        quantity = int(position_value / entry_price)
        
        if quantity == 0:
            return None
        
        # Stop loss and targets
        stop_loss = signal.get('stop_loss', entry_price * 0.97)
        targets = signal.get('targets', {})
        target = targets.get('T1', entry_price * 1.03)
        
        # Simulate bars forward
        exit_price, exit_date, exit_reason = self._find_exit(
            df,
            entry_idx,
            entry_price,
            stop_loss,
            target,
            signal['polarity'],
            timeframe
        )
        
        if exit_price is None:
            return None
        
        # Apply slippage to exit
        exit_price = self._apply_slippage(
            exit_price,
            signal['polarity'],
            'exit'
        )
        
        # Calculate P&L
        if signal['polarity'] == SignalPolarity.BULLISH.value:
            pnl_per_share = exit_price - entry_price
        else:  # Bearish
            pnl_per_share = entry_price - exit_price
        
        gross_pnl = pnl_per_share * quantity
        
        # Transaction costs
        transaction_cost = (entry_price + exit_price) * quantity * \
                          (MarketConfig.SLIPPAGE_BPS + MarketConfig.BROKERAGE_BPS) / 10000
        
        net_pnl = gross_pnl - transaction_cost
        
        # Calculate returns
        ret_pct = (net_pnl / (entry_price * quantity)) * 100
        
        # Build trade result
        trade = {
            'ticker': signal['ticker'],
            'pattern': signal['pattern'],
            'timeframe': timeframe.value,
            'signal_date': signal['date'],
            'entry_date': entry_date,
            'entry_price': round(entry_price, 2),
            'exit_date': exit_date,
            'exit_price': round(exit_price, 2),
            'exit_reason': exit_reason,
            'quantity': quantity,
            'pnl': round(net_pnl, 2),
            'return_pct': round(ret_pct, 2),
            'win': net_pnl > 0,
            'signal_strength': signal['signal_strength'],
            'quality_grade': signal.get('quality_grade', 'C')
        }
        
        # Calculate forward returns for DB
        for bars in [1, 3, 5, 10]:
            if entry_idx + bars < len(df):
                future_price = df.iloc[entry_idx + bars]['close']
                if signal['polarity'] == SignalPolarity.BULLISH.value:
                    trade[f'return_{bars}bar'] = ((future_price - entry_price) / entry_price)
                else:
                    trade[f'return_{bars}bar'] = ((entry_price - future_price) / entry_price)
        
        return trade
    
    def _find_exit(
        self,
        df: pd.DataFrame,
        entry_idx: int,
        entry_price: float,
        stop_loss: float,
        target: float,
        polarity: str,
        timeframe: Timeframe
    ) -> tuple:
        """
        Find exit point (stop loss or target hit)
        
        Returns:
            (exit_price, exit_date, exit_reason)
        """
        # Max holding period
        max_bars = {
            Timeframe.DAILY: 20,
            Timeframe.MINUTE_5: 78,  # 1 trading day
            Timeframe.MINUTE_15: 26,
            Timeframe.MINUTE_30: 13,
            Timeframe.HOUR_1: 7
        }.get(timeframe, 20)
        
        end_idx = min(entry_idx + max_bars, len(df))
        
        for idx in range(entry_idx + 1, end_idx):
            bar = df.iloc[idx]
            
            if polarity == SignalPolarity.BULLISH.value:
                # Check stop loss
                if bar['low'] <= stop_loss:
                    return stop_loss, bar['date'], 'stop_loss'
                
                # Check target
                if bar['high'] >= target:
                    return target, bar['date'], 'target'
            
            else:  # Bearish
                # Check stop loss
                if bar['high'] >= stop_loss:
                    return stop_loss, bar['date'], 'stop_loss'
                
                # Check target
                if bar['low'] <= target:
                    return target, bar['date'], 'target'
        
        # Max holding period reached
        exit_bar = df.iloc[end_idx - 1]
        return exit_bar['close'], exit_bar['date'], 'time_stop'
    
    def _apply_slippage(
        self,
        price: float,
        polarity: str,
        direction: str
    ) -> float:
        """
        Apply realistic slippage
        
        Args:
            price: Base price
            polarity: Signal direction
            direction: 'entry' or 'exit'
            
        Returns:
            Price with slippage
        """
        slippage_pct = MarketConfig.SLIPPAGE_BPS / 10000
        
        if direction == 'entry':
            if polarity == SignalPolarity.BULLISH.value:
                return price * (1 + slippage_pct)  # Buy higher
            else:
                return price * (1 - slippage_pct)  # Sell lower
        else:  # exit
            if polarity == SignalPolarity.BULLISH.value:
                return price * (1 - slippage_pct)  # Sell lower
            else:
                return price * (1 + slippage_pct)  # Cover higher
    
    def get_pattern_stats(
        self,
        pattern: str,
        timeframe: Timeframe
    ) -> Dict:
        """
        Get historical statistics for a pattern
        
        Returns:
            Performance metrics for pattern
        """
        stats = self.db.get_pattern_stats(
            pattern=pattern,
            timeframe=timeframe.value
        )
        
        if stats is None:
            return {
                'pattern': pattern,
                'timeframe': timeframe.value,
                'message': 'Insufficient historical data (min 30 samples required)'
            }
        
        return stats
