"""
Trend Indicators
Moving averages and trend identification
"""

import pandas as pd
import numpy as np


class TrendIndicators:
    """Trend-based indicators"""
    
    @staticmethod
    def calculate_sma(
        series: pd.Series,
        period: int
    ) -> pd.Series:
        """Simple Moving Average"""
        return series.rolling(window=period).mean()
    
    @staticmethod
    def calculate_ema(
        series: pd.Series,
        period: int
    ) -> pd.Series:
        """Exponential Moving Average"""
        return series.ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def identify_trend(
        df: pd.DataFrame,
        fast_period: int = 20,
        slow_period: int = 50
    ) -> pd.Series:
        """
        Identify trend direction
        
        Returns:
            Series with values: 1 (uptrend), -1 (downtrend), 0 (sideways)
        """
        ma_fast = TrendIndicators.calculate_sma(df['close'], fast_period)
        ma_slow = TrendIndicators.calculate_sma(df['close'], slow_period)
        
        trend = pd.Series(0, index=df.index)
        trend[ma_fast > ma_slow] = 1
        trend[ma_fast < ma_slow] = -1
        
        return trend
    
    @staticmethod
    def calculate_adx(
        df: pd.DataFrame,
        period: int = 14
    ) -> pd.Series:
        """
        Average Directional Index
        Measures trend strength (not direction)
        """
        high = df['high']
        low = df['low']
        close = df['close']
        
        # Plus/Minus Directional Movement
        plus_dm = high.diff()
        minus_dm = -low.diff()
        
        plus_dm[plus_dm < 0] = 0
        minus_dm[minus_dm < 0] = 0
        
        # True Range
        tr1 = high - low
        tr2 = abs(high - close.shift(1))
        tr3 = abs(low - close.shift(1))
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        # Smoothed TR and DM
        atr = tr.ewm(span=period, adjust=False).mean()
        plus_di = 100 * (plus_dm.ewm(span=period, adjust=False).mean() / atr)
        minus_di = 100 * (minus_dm.ewm(span=period, adjust=False).mean() / atr)
        
        # ADX
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.ewm(span=period, adjust=False).mean()
        
        return adx
