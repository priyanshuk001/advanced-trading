"""
Complete Pattern Registry
All patterns registered here
"""

from typing import List, Type
from core.enums import Timeframe
from patterns.base import BasePattern

# Daily patterns
from patterns.daily_patterns import (
    DailyHammer,
    DailyInvertedHammer,
    DailyShootingStar,
    DailyBullishEngulfing,
    DailyBearishEngulfing,
    DailyMorningStar,
    DailyEveningStar,
    DailyPiercingLine,
    DailyDarkCloudCover,
    DailyDoji,
    DailyBullishHarami,
    DailyBearishHarami
)

# Intraday patterns
from patterns.intraday_patterns import (
    IntradayHammer,
    IntradayShootingStar,
    IntradayBullishEngulfing,
    IntradayBearishEngulfing,
    IntradayDoji
)


class PatternRegistry:
    """Central registry for all pattern detectors"""
    
    def __init__(self):
        self._daily_patterns = [
            DailyHammer,
            DailyInvertedHammer,
            DailyShootingStar,
            DailyBullishEngulfing,
            DailyBearishEngulfing,
            DailyMorningStar,
            DailyEveningStar,
            DailyPiercingLine,
            DailyDarkCloudCover,
            DailyDoji,
            DailyBullishHarami,
            DailyBearishHarami
        ]
        
        self._intraday_patterns = [
            IntradayHammer,
            IntradayShootingStar,
            IntradayBullishEngulfing,
            IntradayBearishEngulfing,
            IntradayDoji
        ]
    
    def get_patterns(self, timeframe: Timeframe) -> List[Type[BasePattern]]:
        """Get pattern classes for timeframe"""
        if timeframe == Timeframe.DAILY:
            return self._daily_patterns
        else:
            return self._intraday_patterns
    
    def register_pattern(self, pattern_class: Type[BasePattern], timeframe: Timeframe):
        """Register new pattern dynamically"""
        if timeframe == Timeframe.DAILY:
            if pattern_class not in self._daily_patterns:
                self._daily_patterns.append(pattern_class)
        else:
            if pattern_class not in self._intraday_patterns:
                self._intraday_patterns.append(pattern_class)
    
    def get_all_pattern_names(self) -> dict:
        """Get all registered pattern names"""
        return {
            'daily': [p.pattern_type.value for p in self._daily_patterns],
            'intraday': [p.pattern_type.value for p in self._intraday_patterns]
        }
