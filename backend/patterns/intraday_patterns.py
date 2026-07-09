"""
Complete Intraday (5m) Pattern Library
VWAP-aware, session-sensitive patterns
"""

import pandas as pd
from datetime import time
from typing import Dict, Optional

from patterns.base import BasePattern, CandleFeatures
from core.enums import PatternType, Timeframe
from core.config import MarketConfig


class IntradayHammer(BasePattern):
    """5m Hammer with VWAP confirmation"""
    pattern_type = PatternType.HAMMER
    min_candles = 1
    
    def detect(self, df: pd.DataFrame, idx: int, indicators: Dict[str, pd.Series]) -> Optional[Dict]:
        if idx < 50:
            return None
        
        if not self._is_valid_trading_time(df.iloc[idx]):
            return None
        
        atr = indicators['atr']
        features = CandleFeatures(df, idx, atr)
        
        # Stricter for 5m
        if features.body_strength > 0.4:
            return None
        if features.lower_shadow_strength < 2.0:
            return None
        if features.upper_shadow_strength > 0.2:
            return None
        
        # Confirmations
        confirmations = {}
        
        vwap = indicators['vwap'].iloc[idx]
        close = df['close'].iloc[idx]
        confirmations['below_vwap'] = close < vwap
        confirmations['bounce_from_vwap'] = abs(features.low - vwap) / vwap < 0.005
        
        rvol = indicators['rvol'].iloc[idx]
        confirmations['high_rvol'] = rvol > 1.8
        
        session = self._get_session(df.iloc[idx])
        confirmations['valid_session'] = session in ['morning', 'afternoon']
        
        recent_lows = df['low'].iloc[idx-10:idx]
        is_near_low = features.low <= recent_lows.min() * 1.002
        confirmations['at_support'] = is_near_low
        
        strength = self.calculate_pattern_strength(features, confirmations)
        
        if sum(confirmations.values()) < 3:
            return None
        
        return self.build_signal(df, idx, [idx], strength, confirmations)
    
    def _is_valid_trading_time(self, row: pd.Series) -> bool:
        if not hasattr(row.name, 'time'):
            return True
        t = row.name.time()
        return time(9, 30) <= t < time(15, 15)
    
    def _get_session(self, row: pd.Series) -> str:
        if not hasattr(row.name, 'time'):
            return 'unknown'
        t = row.name.time()
        if time(9, 15) <= t < time(9, 30):
            return 'opening'
        elif time(9, 30) <= t < time(12, 0):
            return 'morning'
        elif time(12, 0) <= t < time(15, 15):
            return 'afternoon'
        else:
            return 'closing'


class IntradayShootingStar(BasePattern):
    """5m Shooting Star at resistance"""
    pattern_type = PatternType.SHOOTING_STAR
    min_candles = 1
    
    def detect(self, df: pd.DataFrame, idx: int, indicators: Dict[str, pd.Series]) -> Optional[Dict]:
        if idx < 50:
            return None
        
        if not self._is_valid_trading_time(df.iloc[idx]):
            return None
        
        atr = indicators['atr']
        features = CandleFeatures(df, idx, atr)
        
        if features.body_strength > 0.4:
            return None
        if features.upper_shadow_strength < 2.0:
            return None
        if features.lower_shadow_strength > 0.2:
            return None
        
        # Confirmations
        confirmations = {}
        
        vwap = indicators['vwap'].iloc[idx]
        confirmations['above_vwap'] = df['close'].iloc[idx] > vwap
        confirmations['rejection_from_vwap'] = abs(features.high - vwap) / vwap < 0.005
        
        rvol = indicators['rvol'].iloc[idx]
        confirmations['high_rvol'] = rvol > 1.8
        
        session = self._get_session(df.iloc[idx])
        confirmations['valid_session'] = session in ['morning', 'afternoon']
        
        recent_highs = df['high'].iloc[idx-10:idx]
        confirmations['at_resistance'] = features.high >= recent_highs.max() * 0.998
        
        strength = self.calculate_pattern_strength(features, confirmations)
        
        if sum(confirmations.values()) < 3:
            return None
        
        return self.build_signal(df, idx, [idx], strength, confirmations)
    
    def _is_valid_trading_time(self, row: pd.Series) -> bool:
        if not hasattr(row.name, 'time'):
            return True
        t = row.name.time()
        return time(9, 30) <= t < time(15, 15)
    
    def _get_session(self, row: pd.Series) -> str:
        if not hasattr(row.name, 'time'):
            return 'unknown'
        t = row.name.time()
        if time(9, 30) <= t < time(12, 0):
            return 'morning'
        elif time(12, 0) <= t < time(15, 15):
            return 'afternoon'
        else:
            return 'other'


class IntradayBullishEngulfing(BasePattern):
    """5m Bullish Engulfing with VWAP reclaim"""
    pattern_type = PatternType.BULLISH_ENGULFING
    min_candles = 2
    
    def detect(self, df: pd.DataFrame, idx: int, indicators: Dict[str, pd.Series]) -> Optional[Dict]:
        if idx < 50:
            return None
        
        if not self._is_valid_trading_time(df.iloc[idx]):
            return None
        
        atr = indicators['atr']
        prev_feat = CandleFeatures(df, idx-1, atr)
        curr_feat = CandleFeatures(df, idx, atr)
        
        if not prev_feat.is_bearish or not curr_feat.is_bullish:
            return None
        
        if curr_feat.open >= prev_feat.close or curr_feat.close <= prev_feat.open:
            return None
        
        # Confirmations
        confirmations = {}
        
        vwap_curr = indicators['vwap'].iloc[idx]
        vwap_prev = indicators['vwap'].iloc[idx-1]
        
        prev_below = prev_feat.close < vwap_prev
        curr_above = curr_feat.close > vwap_curr
        confirmations['vwap_reclaim'] = prev_below and curr_above
        
        vol_expansion = df['volume'].iloc[idx] > df['volume'].iloc[idx-1] * 1.5
        confirmations['volume_confirmation'] = vol_expansion
        
        recent_high = df['high'].iloc[idx-10:idx].max()
        confirmations['breakout'] = curr_feat.close > recent_high
        
        strength = self.calculate_pattern_strength(curr_feat, confirmations)
        
        if sum(confirmations.values()) < 2:
            return None
        
        return self.build_signal(df, idx, [idx-1, idx], strength, confirmations)
    
    def _is_valid_trading_time(self, row: pd.Series) -> bool:
        if not hasattr(row.name, 'time'):
            return True
        t = row.name.time()
        return time(9, 30) <= t < time(15, 15)


class IntradayBearishEngulfing(BasePattern):
    """5m Bearish Engulfing with VWAP rejection"""
    pattern_type = PatternType.BEARISH_ENGULFING
    min_candles = 2
    
    def detect(self, df: pd.DataFrame, idx: int, indicators: Dict[str, pd.Series]) -> Optional[Dict]:
        if idx < 50:
            return None
        
        if not self._is_valid_trading_time(df.iloc[idx]):
            return None
        
        atr = indicators['atr']
        prev_feat = CandleFeatures(df, idx-1, atr)
        curr_feat = CandleFeatures(df, idx, atr)
        
        if not prev_feat.is_bullish or not curr_feat.is_bearish:
            return None
        
        if curr_feat.open <= prev_feat.close or curr_feat.close >= prev_feat.open:
            return None
        
        # Confirmations
        confirmations = {}
        
        vwap_curr = indicators['vwap'].iloc[idx]
        vwap_prev = indicators['vwap'].iloc[idx-1]
        
        prev_above = prev_feat.close > vwap_prev
        curr_below = curr_feat.close < vwap_curr
        confirmations['vwap_rejection'] = prev_above and curr_below
        
        vol_expansion = df['volume'].iloc[idx] > df['volume'].iloc[idx-1] * 1.5
        confirmations['volume_confirmation'] = vol_expansion
        
        recent_low = df['low'].iloc[idx-10:idx].min()
        confirmations['breakdown'] = curr_feat.close < recent_low
        
        strength = self.calculate_pattern_strength(curr_feat, confirmations)
        
        if sum(confirmations.values()) < 2:
            return None
        
        return self.build_signal(df, idx, [idx-1, idx], strength, confirmations)
    
    def _is_valid_trading_time(self, row: pd.Series) -> bool:
        if not hasattr(row.name, 'time'):
            return True
        t = row.name.time()
        return time(9, 30) <= t < time(15, 15)


# Add Doji for intraday
class IntradayDoji(BasePattern):
    """5m Doji - Momentum pause"""
    pattern_type = PatternType.DOJI
    min_candles = 1
    
    def detect(self, df: pd.DataFrame, idx: int, indicators: Dict[str, pd.Series]) -> Optional[Dict]:
        if idx < 50:
            return None
        
        if not self._is_valid_trading_time(df.iloc[idx]):
            return None
        
        atr = indicators['atr']
        features = CandleFeatures(df, idx, atr)
        
        if not features.is_doji:
            return None
        
        if features.range_strength < 0.5:
            return None
        
        # Confirmations
        confirmations = {}
        
        vwap = indicators['vwap'].iloc[idx]
        confirmations['at_vwap'] = abs(features.close - vwap) / vwap < 0.002
        
        rvol = indicators['rvol'].iloc[idx]
        confirmations['volume'] = rvol > 1.2
        
        strength = self.calculate_pattern_strength(features, confirmations)
        
        if sum(confirmations.values()) < 1:
            return None
        
        return self.build_signal(df, idx, [idx], strength, confirmations)
    
    def _is_valid_trading_time(self, row: pd.Series) -> bool:
        if not hasattr(row.name, 'time'):
            return True
        t = row.name.time()
        return time(9, 30) <= t < time(15, 15)
