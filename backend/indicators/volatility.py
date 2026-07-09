"""
Volatility Indicators
ATR-based normalization for adaptive pattern detection
"""

import pandas as pd
import numpy as np
from typing import Optional

class VolatilityIndicators:
    """Volatility-based indicators"""
    
    @staticmethod
    def calculate_atr(
        df: pd.DataFrame,
        period: int = 14
    ) -> pd.Series:
        """
        Calculate Average True Range (ATR)
        
        Args:
            df: OHLCV dataframe
            period: Lookback period
            
        Returns:
            ATR series
        """
        high = df['high']
        low = df['low']
        close = df['close'].shift(1)
        
        # True Range components
        tr1 = high - low
        tr2 = abs(high - close)
        tr3 = abs(low - close)
        
        # True Range
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        # ATR as EMA of TR
        atr = tr.ewm(span=period, adjust=False).mean()
        
        return atr
    
    @staticmethod
    def normalize_by_atr(
        value: pd.Series,
        atr: pd.Series,
        min_atr: float = 0.0001
    ) -> pd.Series:
        """
        Normalize values by ATR to make them volatility-adjusted
        
        Args:
            value: Raw value to normalize
            atr: ATR series
            min_atr: Minimum ATR to avoid division by zero
            
        Returns:
            Normalized value
        """
        atr_safe = atr.clip(lower=min_atr)
        return value / atr_safe
    
    @staticmethod
    def calculate_historical_volatility(
        df: pd.DataFrame,
        period: int = 20
    ) -> pd.Series:
        """
        Calculate historical volatility (annualized)
        
        Args:
            df: OHLCV dataframe
            period: Lookback period
            
        Returns:
            Historical volatility
        """
        returns = df['close'].pct_change()
        vol = returns.rolling(window=period).std() * np.sqrt(252)
        return vol
    
    @staticmethod
    def identify_regime(
        df: pd.DataFrame,
        atr_period: int = 14,
        vol_period: int = 20
    ) -> pd.Series:
        """
        Identify market regime
        
        Returns:
            Series with regime labels
        """
        from core.enums import MarketRegime
        
        # Calculate indicators
        atr = VolatilityIndicators.calculate_atr(df, atr_period)
        atr_pct = (atr / df['close']) * 100
        
        # Moving averages for trend
        ma20 = df['close'].rolling(20).mean()
        ma50 = df['close'].rolling(50).mean()
        
        # Regime classification
        regime = pd.Series(index=df.index, dtype=str)
        
        # Trending up
        regime[(df['close'] > ma20) & (ma20 > ma50) & (atr_pct < 3)] = MarketRegime.TRENDING_UP
        
        # Trending down
        regime[(df['close'] < ma20) & (ma20 < ma50) & (atr_pct < 3)] = MarketRegime.TRENDING_DOWN
        
        # Volatile
        regime[atr_pct > 4] = MarketRegime.VOLATILE
        
        # Quiet
        regime[atr_pct < 1.5] = MarketRegime.QUIET
        
        # Ranging (default)
        regime[regime.isna()] = MarketRegime.RANGING
        
        return regime
