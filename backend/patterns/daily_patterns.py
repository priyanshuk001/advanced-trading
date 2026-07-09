"""
Complete Daily Pattern Library
All major candlestick patterns for swing trading
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional

from patterns.base import BasePattern, CandleFeatures
from core.enums import PatternType, Timeframe, MarketRegime


class DailyHammer(BasePattern):
    """Hammer - Bullish reversal at support"""
    pattern_type = PatternType.HAMMER
    min_candles = 1
    
    def detect(self, df: pd.DataFrame, idx: int, indicators: Dict[str, pd.Series]) -> Optional[Dict]:
        if idx < 20:
            return None
        
        atr = indicators['atr']
        features = CandleFeatures(df, idx, atr)
        
        # ATR-normalized rules
        if features.body_strength > 0.5:
            return None
        if features.lower_shadow_strength < 1.5:
            return None
        if features.upper_shadow_strength > 0.3:
            return None
        
        # Context checks
        confirmations = {}
        ma20 = indicators['ma20'].iloc[idx]
        prev_closes = df['close'].iloc[idx-5:idx]
        is_downtrend = (prev_closes < ma20).sum() >= 3
        confirmations['downtrend_context'] = is_downtrend
        
        rvol = indicators['rvol'].iloc[idx]
        confirmations['volume_surge'] = rvol > 1.3
        
        regime = indicators['regime'].iloc[idx]
        confirmations['regime_ok'] = regime != MarketRegime.VOLATILE
        
        strength = self.calculate_pattern_strength(features, confirmations)
        
        if sum(confirmations.values()) < 2:
            return None
        
        return self.build_signal(df, idx, [idx], strength, confirmations)


class DailyInvertedHammer(BasePattern):
    """Inverted Hammer - Bullish reversal with rejection"""
    pattern_type = PatternType.INVERTED_HAMMER
    min_candles = 1
    
    def detect(self, df: pd.DataFrame, idx: int, indicators: Dict[str, pd.Series]) -> Optional[Dict]:
        if idx < 20:
            return None
        
        atr = indicators['atr']
        features = CandleFeatures(df, idx, atr)
        
        # Small body
        if features.body_strength > 0.5:
            return None
        
        # Long upper shadow
        if features.upper_shadow_strength < 1.5:
            return None
        
        # Short lower shadow
        if features.lower_shadow_strength > 0.3:
            return None
        
        # Confirmations
        confirmations = {}
        
        # Downtrend context
        ma20 = indicators['ma20'].iloc[idx]
        confirmations['downtrend'] = df['close'].iloc[idx] < ma20
        
        # Near support
        recent_lows = df['low'].iloc[idx-10:idx]
        confirmations['near_support'] = features.low <= recent_lows.min() * 1.01
        
        rvol = indicators['rvol'].iloc[idx]
        confirmations['volume'] = rvol > 1.2
        
        strength = self.calculate_pattern_strength(features, confirmations)
        
        if sum(confirmations.values()) < 2:
            return None
        
        return self.build_signal(df, idx, [idx], strength, confirmations)


class DailyShootingStar(BasePattern):
    """Shooting Star - Bearish reversal at resistance"""
    pattern_type = PatternType.SHOOTING_STAR
    min_candles = 1
    
    def detect(self, df: pd.DataFrame, idx: int, indicators: Dict[str, pd.Series]) -> Optional[Dict]:
        if idx < 20:
            return None
        
        atr = indicators['atr']
        features = CandleFeatures(df, idx, atr)
        
        # Small body
        if features.body_strength > 0.5:
            return None
        
        # Long upper shadow
        if features.upper_shadow_strength < 1.5:
            return None
        
        # Short lower shadow
        if features.lower_shadow_strength > 0.3:
            return None
        
        # Confirmations
        confirmations = {}
        
        # Uptrend context
        ma20 = indicators['ma20'].iloc[idx]
        confirmations['uptrend'] = df['close'].iloc[idx] > ma20
        
        # Near resistance
        recent_highs = df['high'].iloc[idx-10:idx]
        confirmations['near_resistance'] = features.high >= recent_highs.max() * 0.99
        
        # Volume
        rvol = indicators['rvol'].iloc[idx]
        confirmations['volume'] = rvol > 1.2
        
        strength = self.calculate_pattern_strength(features, confirmations)
        
        if sum(confirmations.values()) < 2:
            return None
        
        return self.build_signal(df, idx, [idx], strength, confirmations)


class DailyBullishEngulfing(BasePattern):
    """Bullish Engulfing - Strong reversal pattern"""
    pattern_type = PatternType.BULLISH_ENGULFING
    min_candles = 2
    
    def detect(self, df: pd.DataFrame, idx: int, indicators: Dict[str, pd.Series]) -> Optional[Dict]:
        if idx < 20:
            return None
        
        atr = indicators['atr']
        prev_feat = CandleFeatures(df, idx-1, atr)
        curr_feat = CandleFeatures(df, idx, atr)
        
        # Pattern geometry
        if not prev_feat.is_bearish or not curr_feat.is_bullish:
            return None
        
        if curr_feat.open >= prev_feat.close or curr_feat.close <= prev_feat.open:
            return None
        
        # Size check
        if curr_feat.body_strength < 1.2 * prev_feat.body_strength:
            return None
        
        # Confirmations
        confirmations = {}
        ma50 = indicators['ma50'].iloc[idx]
        confirmations['below_ma50'] = df['close'].iloc[idx-1] < ma50
        
        vol_ratio = df['volume'].iloc[idx] / df['volume'].iloc[idx-1]
        confirmations['volume_expansion'] = vol_ratio > 1.2
        
        gap_down = curr_feat.open < prev_feat.low
        confirmations['gap_reversal'] = gap_down
        
        strength = self.calculate_pattern_strength(curr_feat, confirmations)
        
        if sum(confirmations.values()) < 1:
            return None
        
        return self.build_signal(df, idx, [idx-1, idx], strength, confirmations)


class DailyBearishEngulfing(BasePattern):
    """Bearish Engulfing - Strong reversal pattern"""
    pattern_type = PatternType.BEARISH_ENGULFING
    min_candles = 2
    
    def detect(self, df: pd.DataFrame, idx: int, indicators: Dict[str, pd.Series]) -> Optional[Dict]:
        if idx < 20:
            return None
        
        atr = indicators['atr']
        prev_feat = CandleFeatures(df, idx-1, atr)
        curr_feat = CandleFeatures(df, idx, atr)
        
        # Pattern geometry
        if not prev_feat.is_bullish or not curr_feat.is_bearish:
            return None
        
        if curr_feat.open <= prev_feat.close or curr_feat.close >= prev_feat.open:
            return None
        
        # Size check
        if curr_feat.body_strength < 1.2 * prev_feat.body_strength:
            return None
        
        # Confirmations
        confirmations = {}
        ma50 = indicators['ma50'].iloc[idx]
        confirmations['above_ma50'] = df['close'].iloc[idx-1] > ma50
        
        vol_ratio = df['volume'].iloc[idx] / df['volume'].iloc[idx-1]
        confirmations['volume_expansion'] = vol_ratio > 1.2
        
        gap_up = curr_feat.open > prev_feat.high
        confirmations['gap_reversal'] = gap_up
        
        strength = self.calculate_pattern_strength(curr_feat, confirmations)
        
        if sum(confirmations.values()) < 1:
            return None
        
        return self.build_signal(df, idx, [idx-1, idx], strength, confirmations)


class DailyMorningStar(BasePattern):
    """Morning Star - 3-candle bullish reversal"""
    pattern_type = PatternType.MORNING_STAR
    min_candles = 3
    
    def detect(self, df: pd.DataFrame, idx: int, indicators: Dict[str, pd.Series]) -> Optional[Dict]:
        if idx < 22:
            return None
        
        atr = indicators['atr']
        
        c1 = CandleFeatures(df, idx-2, atr)  # Bearish candle
        c2 = CandleFeatures(df, idx-1, atr)  # Star (small body)
        c3 = CandleFeatures(df, idx, atr)    # Bullish candle
        
        # C1: Large bearish
        if not c1.is_bearish or c1.body_strength < 0.8:
            return None
        
        # C2: Small body (star)
        if c2.body_strength > 0.4:
            return None
        
        # C2: Gap down
        if c2.open >= c1.close:
            return None
        
        # C3: Large bullish
        if not c3.is_bullish or c3.body_strength < 0.8:
            return None
        
        # C3: Closes above C1 midpoint
        c1_midpoint = (c1.open + c1.close) / 2
        if c3.close <= c1_midpoint:
            return None
        
        # Confirmations
        confirmations = {}
        
        ma50 = indicators['ma50'].iloc[idx]
        confirmations['below_ma50'] = df['close'].iloc[idx-2] < ma50
        
        rvol = indicators['rvol'].iloc[idx]
        confirmations['volume'] = rvol > 1.3
        
        confirmations['strong_reversal'] = c3.close > c1.open
        
        strength = self.calculate_pattern_strength(c3, confirmations)
        
        if sum(confirmations.values()) < 2:
            return None
        
        return self.build_signal(df, idx, [idx-2, idx-1, idx], strength, confirmations)


class DailyEveningStar(BasePattern):
    """Evening Star - 3-candle bearish reversal"""
    pattern_type = PatternType.EVENING_STAR
    min_candles = 3
    
    def detect(self, df: pd.DataFrame, idx: int, indicators: Dict[str, pd.Series]) -> Optional[Dict]:
        if idx < 22:
            return None
        
        atr = indicators['atr']
        
        c1 = CandleFeatures(df, idx-2, atr)  # Bullish
        c2 = CandleFeatures(df, idx-1, atr)  # Star
        c3 = CandleFeatures(df, idx, atr)    # Bearish
        
        # C1: Large bullish
        if not c1.is_bullish or c1.body_strength < 0.8:
            return None
        
        # C2: Small body
        if c2.body_strength > 0.4:
            return None
        
        # C2: Gap up
        if c2.open <= c1.close:
            return None
        
        # C3: Large bearish
        if not c3.is_bearish or c3.body_strength < 0.8:
            return None
        
        # C3: Closes below C1 midpoint
        c1_midpoint = (c1.open + c1.close) / 2
        if c3.close >= c1_midpoint:
            return None
        
        # Confirmations
        confirmations = {}
        
        ma50 = indicators['ma50'].iloc[idx]
        confirmations['above_ma50'] = df['close'].iloc[idx-2] > ma50
        
        rvol = indicators['rvol'].iloc[idx]
        confirmations['volume'] = rvol > 1.3
        
        confirmations['strong_reversal'] = c3.close < c1.open
        
        strength = self.calculate_pattern_strength(c3, confirmations)
        
        if sum(confirmations.values()) < 2:
            return None
        
        return self.build_signal(df, idx, [idx-2, idx-1, idx], strength, confirmations)


class DailyPiercingLine(BasePattern):
    """Piercing Line - Bullish reversal"""
    pattern_type = PatternType.PIERCING_LINE
    min_candles = 2
    
    def detect(self, df: pd.DataFrame, idx: int, indicators: Dict[str, pd.Series]) -> Optional[Dict]:
        if idx < 20:
            return None
        
        atr = indicators['atr']
        prev_feat = CandleFeatures(df, idx-1, atr)
        curr_feat = CandleFeatures(df, idx, atr)
        
        # Prev: Bearish
        if not prev_feat.is_bearish:
            return None
        
        # Curr: Bullish
        if not curr_feat.is_bullish:
            return None
        
        # Gap down opening
        if curr_feat.open >= prev_feat.close:
            return None
        
        # Close above 50% of prev body
        prev_midpoint = (prev_feat.open + prev_feat.close) / 2
        if curr_feat.close <= prev_midpoint:
            return None
        
        # But below prev open
        if curr_feat.close >= prev_feat.open:
            return None
        
        # Confirmations
        confirmations = {}
        
        ma20 = indicators['ma20'].iloc[idx]
        confirmations['downtrend'] = df['close'].iloc[idx-1] < ma20
        
        rvol = indicators['rvol'].iloc[idx]
        confirmations['volume'] = rvol > 1.2
        
        strength = self.calculate_pattern_strength(curr_feat, confirmations)
        
        if sum(confirmations.values()) < 1:
            return None
        
        return self.build_signal(df, idx, [idx-1, idx], strength, confirmations)


class DailyDarkCloudCover(BasePattern):
    """Dark Cloud Cover - Bearish reversal"""
    pattern_type = PatternType.DARK_CLOUD_COVER
    min_candles = 2
    
    def detect(self, df: pd.DataFrame, idx: int, indicators: Dict[str, pd.Series]) -> Optional[Dict]:
        if idx < 20:
            return None
        
        atr = indicators['atr']
        prev_feat = CandleFeatures(df, idx-1, atr)
        curr_feat = CandleFeatures(df, idx, atr)
        
        # Prev: Bullish
        if not prev_feat.is_bullish:
            return None
        
        # Curr: Bearish
        if not curr_feat.is_bearish:
            return None
        
        # Gap up opening
        if curr_feat.open <= prev_feat.close:
            return None
        
        # Close below 50% of prev body
        prev_midpoint = (prev_feat.open + prev_feat.close) / 2
        if curr_feat.close >= prev_midpoint:
            return None
        
        # But above prev open
        if curr_feat.close <= prev_feat.open:
            return None
        
        # Confirmations
        confirmations = {}
        
        ma20 = indicators['ma20'].iloc[idx]
        confirmations['uptrend'] = df['close'].iloc[idx-1] > ma20
        
        rvol = indicators['rvol'].iloc[idx]
        confirmations['volume'] = rvol > 1.2
        
        strength = self.calculate_pattern_strength(curr_feat, confirmations)
        
        if sum(confirmations.values()) < 1:
            return None
        
        return self.build_signal(df, idx, [idx-1, idx], strength, confirmations)


class DailyDoji(BasePattern):
    """Doji - Indecision/reversal"""
    pattern_type = PatternType.DOJI
    min_candles = 1
    
    def detect(self, df: pd.DataFrame, idx: int, indicators: Dict[str, pd.Series]) -> Optional[Dict]:
        if idx < 20:
            return None
        
        atr = indicators['atr']
        features = CandleFeatures(df, idx, atr)
        
        # Very small body relative to range
        if not features.is_doji:
            return None
        
        # Must have meaningful shadows
        if features.range_strength < 0.5:
            return None
        
        # Confirmations
        confirmations = {}
        
        # Trend exhaustion
        trend = indicators['trend'].iloc[idx]
        ma20 = indicators['ma20'].iloc[idx]
        
        if trend == 1:  # Uptrend
            confirmations['uptrend_exhaustion'] = True
        elif trend == -1:  # Downtrend
            confirmations['downtrend_exhaustion'] = True
        
        # Volume
        rvol = indicators['rvol'].iloc[idx]
        confirmations['volume'] = rvol > 1.1
        
        strength = self.calculate_pattern_strength(features, confirmations)
        
        if sum(confirmations.values()) < 1:
            return None
        
        return self.build_signal(df, idx, [idx], strength, confirmations)


class DailyBullishHarami(BasePattern):
    """Bullish Harami - Inside day reversal"""
    pattern_type = PatternType.BULLISH_HARAMI
    min_candles = 2
    
    def detect(self, df: pd.DataFrame, idx: int, indicators: Dict[str, pd.Series]) -> Optional[Dict]:
        if idx < 20:
            return None
        
        atr = indicators['atr']
        prev_feat = CandleFeatures(df, idx-1, atr)
        curr_feat = CandleFeatures(df, idx, atr)
        
        # Prev: Large bearish
        if not prev_feat.is_bearish or prev_feat.body_strength < 0.8:
            return None
        
        # Curr: Small bullish inside prev
        if not curr_feat.is_bullish:
            return None
        
        # Inside bar check
        if curr_feat.high >= prev_feat.high or curr_feat.low <= prev_feat.low:
            return None
        
        # Confirmations
        confirmations = {}
        
        ma20 = indicators['ma20'].iloc[idx]
        confirmations['downtrend'] = df['close'].iloc[idx-1] < ma20
        
        strength = self.calculate_pattern_strength(curr_feat, confirmations)
        
        return self.build_signal(df, idx, [idx-1, idx], strength, confirmations)


class DailyBearishHarami(BasePattern):
    """Bearish Harami - Inside day reversal"""
    pattern_type = PatternType.BEARISH_HARAMI
    min_candles = 2
    
    def detect(self, df: pd.DataFrame, idx: int, indicators: Dict[str, pd.Series]) -> Optional[Dict]:
        if idx < 20:
            return None
        
        atr = indicators['atr']
        prev_feat = CandleFeatures(df, idx-1, atr)
        curr_feat = CandleFeatures(df, idx, atr)
        
        # Prev: Large bullish
        if not prev_feat.is_bullish or prev_feat.body_strength < 0.8:
            return None
        
        # Curr: Small bearish inside prev
        if not curr_feat.is_bearish:
            return None
        
        # Inside bar check
        if curr_feat.high >= prev_feat.high or curr_feat.low <= prev_feat.low:
            return None
        
        # Confirmations
        confirmations = {}
        
        ma20 = indicators['ma20'].iloc[idx]
        confirmations['uptrend'] = df['close'].iloc[idx-1] > ma20
        
        strength = self.calculate_pattern_strength(curr_feat, confirmations)
        
        return self.build_signal(df, idx, [idx-1, idx], strength, confirmations)
