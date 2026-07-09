"""
Confirmation Engine
NO SIGNAL without confirmation candle
"""

import pandas as pd
from typing import Dict, Optional, List
from datetime import datetime

from core.enums import Timeframe, SignalPolarity, ConfirmationType


class ConfirmationEngine:
    """
    Validates signals with next-candle confirmation
    """
    
    def __init__(self, timeframe: Timeframe):
        self.timeframe = timeframe
    
    def wait_for_confirmation(
        self,
        signal: Dict,
        df: pd.DataFrame,
        signal_idx: int
    ) -> Optional[Dict]:
        """
        Check if next candle confirms the pattern
        
        Args:
            signal: Detected pattern signal
            df: OHLCV dataframe
            signal_idx: Index where pattern detected
            
        Returns:
            Confirmed signal with entry details, or None
        """
        # Need next candle for confirmation
        if signal_idx + 1 >= len(df):
            signal['status'] = 'pending_confirmation'
            return None
        
        confirmation_idx = signal_idx + 1
        conf_candle = df.iloc[confirmation_idx]
        pattern_candle = df.iloc[signal_idx]
        
        polarity = SignalPolarity(signal['polarity'])
        
        # Confirmation checks
        confirmed = self._check_price_confirmation(
            pattern_candle, conf_candle, polarity
        )
        
        if not confirmed:
            signal['status'] = 'rejected'
            return None
        
        # Build confirmed signal
        confirmed_signal = signal.copy()
        confirmed_signal['status'] = 'confirmed'
        confirmed_signal['confirmation_date'] = conf_candle.get('date', conf_candle.name)
        
        # Entry price (open of confirmation candle)
        confirmed_signal['entry_price'] = conf_candle['open']
        
        # Stop loss and targets
        sl, targets = self._calculate_levels(
            pattern_candle, conf_candle, polarity, df, signal_idx
        )
        
        confirmed_signal['stop_loss'] = sl
        confirmed_signal['targets'] = targets
        
        return confirmed_signal
    
    def _check_price_confirmation(
        self,
        pattern_candle: pd.Series,
        conf_candle: pd.Series,
        polarity: SignalPolarity
    ) -> bool:
        """
        Check if confirmation candle validates pattern
        
        Bullish: Confirmation candle closes above pattern high
        Bearish: Confirmation candle closes below pattern low
        """
        if polarity == SignalPolarity.BULLISH:
            return conf_candle['close'] > pattern_candle['high']
        
        elif polarity == SignalPolarity.BEARISH:
            return conf_candle['close'] < pattern_candle['low']
        
        return False
    
    def _calculate_levels(
        self,
        pattern_candle: pd.Series,
        conf_candle: pd.Series,
        polarity: SignalPolarity,
        df: pd.DataFrame,
        idx: int
    ) -> tuple:
        """
        Calculate stop loss and target levels
        
        Returns:
            (stop_loss, targets_dict)
        """
        # ATR-based stops
        atr = self._get_atr(df, idx)
        
        if polarity == SignalPolarity.BULLISH:
            stop_loss = pattern_candle['low'] - (0.5 * atr)
            
            targets = {
                'T1': conf_candle['open'] + (1.0 * atr),
                'T2': conf_candle['open'] + (2.0 * atr),
                'T3': conf_candle['open'] + (3.0 * atr)
            }
        
        else:  # Bearish
            stop_loss = pattern_candle['high'] + (0.5 * atr)
            
            targets = {
                'T1': conf_candle['open'] - (1.0 * atr),
                'T2': conf_candle['open'] - (2.0 * atr),
                'T3': conf_candle['open'] - (3.0 * atr)
            }
        
        return round(stop_loss, 2), {k: round(v, 2) for k, v in targets.items()}
    
    def _get_atr(self, df: pd.DataFrame, idx: int, period: int = 14) -> float:
        """Quick ATR calculation"""
        from indicators.volatility import VolatilityIndicators
        
        atr_series = VolatilityIndicators.calculate_atr(df.iloc[:idx+1], period)
        return atr_series.iloc[-1]
