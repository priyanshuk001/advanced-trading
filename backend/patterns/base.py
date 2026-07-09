"""
Base Pattern Class
All pattern detectors inherit from this
"""

import pandas as pd
import numpy as np
from abc import ABC, abstractmethod
from typing import Dict, Optional, List
from datetime import datetime

from core.enums import PatternType, SignalPolarity, Timeframe
from core.config import MarketConfig
from indicators.volatility import VolatilityIndicators
from indicators.volume import VolumeIndicators


class CandleFeatures:
    """Extract normalized candle features"""
    
    def __init__(self, df: pd.DataFrame, idx: int, atr: pd.Series):
        """
        Args:
            df: OHLCV dataframe
            idx: Current candle index
            atr: ATR series
        """
        self.row = df.iloc[idx]
        self.atr = atr.iloc[idx]
        
        # Raw values
        self.open = self.row['open']
        self.high = self.row['high']
        self.low = self.row['low']
        self.close = self.row['close']
        self.volume = self.row['volume']
        
        # Derived raw values
        self.body = abs(self.close - self.open)
        self.upper_shadow = self.high - max(self.open, self.close)
        self.lower_shadow = min(self.open, self.close) - self.low
        self.range = self.high - self.low
        
        # Normalized features (volatility-adjusted)
        if self.atr > 0:
            self.body_strength = self.body / self.atr
            self.upper_shadow_strength = self.upper_shadow / self.atr
            self.lower_shadow_strength = self.lower_shadow / self.atr
            self.range_strength = self.range / self.atr
        else:
            self.body_strength = 0
            self.upper_shadow_strength = 0
            self.lower_shadow_strength = 0
            self.range_strength = 0
        
        # Direction
        self.is_bullish = self.close > self.open
        self.is_bearish = self.close < self.open
        self.is_doji = self.body < (0.1 * self.range)


class BasePattern(ABC):
    """
    Abstract base class for all candlestick patterns
    """
    
    pattern_type: PatternType = None
    min_candles: int = 1
    
    def __init__(self, timeframe: Timeframe):
        """
        Args:
            timeframe: Trading timeframe
        """
        self.timeframe = timeframe
        self.config = MarketConfig()
    
    @abstractmethod
    def detect(
        self,
        df: pd.DataFrame,
        idx: int,
        indicators: Dict[str, pd.Series]
    ) -> Optional[Dict]:
        """
        Detect pattern at given index
        
        Args:
            df: OHLCV dataframe with calculated indicators
            idx: Current index to check
            indicators: Dict of pre-calculated indicators
                - 'atr': ATR series
                - 'vwap': VWAP series (intraday only)
                - 'rvol': Relative volume
                - 'ma20', 'ma50': Moving averages
                - 'regime': Market regime
                
        Returns:
            Pattern dict if detected, None otherwise
        """
        pass
    
    def calculate_pattern_strength(
        self,
        features: CandleFeatures,
        confirmations: Dict[str, bool]
    ) -> float:
        """
        Calculate pattern strength (0 to 1)
        
        Args:
            features: Extracted candle features
            confirmations: Dict of confirmation checks
            
        Returns:
            Strength score
        """
        base_strength = 0.5
        
        # Geometric quality
        if features.body_strength > 0.8:
            base_strength += 0.15
        if features.range_strength > 1.0:
            base_strength += 0.10
        
        # Confirmations
        for conf_type, is_met in confirmations.items():
            if is_met:
                base_strength += 0.08
        
        return min(base_strength, 1.0)
    
    def get_polarity(self) -> SignalPolarity:
        """Get pattern polarity"""
        if 'bullish' in self.pattern_type.value:
            return SignalPolarity.BULLISH
        elif 'bearish' in self.pattern_type.value:
            return SignalPolarity.BEARISH
        else:
            return SignalPolarity.NEUTRAL
    
    def build_signal(
        self,
        df: pd.DataFrame,
        idx: int,
        pattern_candles: List[int],
        strength: float,
        confirmations: Dict[str, bool]
    ) -> Dict:
        """
        Build standardized signal output
        
        Args:
            df: OHLCV dataframe
            idx: Detection index
            pattern_candles: Indices of candles forming pattern
            strength: Pattern strength
            confirmations: Confirmation checks
            
        Returns:
            Signal dictionary
        """
        row = df.iloc[idx]
        
        return {
            'pattern': self.pattern_type.value,
            'polarity': self.get_polarity().value,
            'date': row['date'] if 'date' in df.columns else row.name,
            'timeframe': self.timeframe.value,
            'signal_strength': round(strength, 3),
            'pattern_bars': [
                df.iloc[i]['date'] if 'date' in df.columns else df.iloc[i].name
                for i in pattern_candles
            ],
            'confirmations': confirmations,
            'requires_confirmation': True,
            'entry_price': None,  # Set by confirmation engine
            'stop_loss': None,
            'targets': None
        }
