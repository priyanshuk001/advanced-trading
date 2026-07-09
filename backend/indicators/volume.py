"""
Volume and VWAP Indicators
Critical for 5-minute pattern confirmation
"""

import pandas as pd
import numpy as np
from datetime import time

class VolumeIndicators:
    """Volume-based indicators"""
    
    @staticmethod
    def calculate_vwap(
        df: pd.DataFrame,
        session_reset: bool = True
    ) -> pd.Series:
        """
        Calculate Volume Weighted Average Price
        
        Args:
            df: OHLCV dataframe with datetime index
            session_reset: Reset VWAP daily (for intraday)
            
        Returns:
            VWAP series
        """
        typical_price = (df['high'] + df['low'] + df['close']) / 3
        volume_price = typical_price * df['volume']
        
        if session_reset and hasattr(df.index, 'date'):
            # Reset VWAP each trading day
            df['date'] = df.index.date
            cumulative_vp = df.groupby('date')['volume_price'].cumsum()
            cumulative_vol = df.groupby('date')['volume'].cumsum()
            vwap = cumulative_vp / cumulative_vol
            df.drop('date', axis=1, inplace=True)
        else:
            # Continuous VWAP
            cumulative_vp = volume_price.cumsum()
            cumulative_vol = df['volume'].cumsum()
            vwap = cumulative_vp / cumulative_vol
        
        return vwap
    
    @staticmethod
    def calculate_rvol(
        df: pd.DataFrame,
        period: int = 20
    ) -> pd.Series:
        """
        Calculate Relative Volume (RVOL)
        
        RVOL = Current Volume / Average Volume
        
        Args:
            df: OHLCV dataframe
            period: Lookback period for average
            
        Returns:
            RVOL series
        """
        avg_volume = df['volume'].rolling(window=period).mean()
        rvol = df['volume'] / avg_volume
        return rvol
    
    @staticmethod
    def detect_volume_surge(
        df: pd.DataFrame,
        threshold: float = 1.5,
        period: int = 20
    ) -> pd.Series:
        """
        Detect volume surges
        
        Args:
            df: OHLCV dataframe
            threshold: Multiplier for surge detection
            period: Lookback period
            
        Returns:
            Boolean series indicating surges
        """
        rvol = VolumeIndicators.calculate_rvol(df, period)
        return rvol > threshold
    
    @staticmethod
    def calculate_obv(df: pd.DataFrame) -> pd.Series:
        """
        On-Balance Volume
        
        Args:
            df: OHLCV dataframe
            
        Returns:
            OBV series
        """
        obv = (np.sign(df['close'].diff()) * df['volume']).fillna(0).cumsum()
        return obv
