"""
Enumerations for Pattern Engine
"""

from enum import Enum

class PatternType(str, Enum):
    """Candlestick pattern types"""
    HAMMER = "hammer"
    INVERTED_HAMMER = "inverted_hammer"
    HANGING_MAN = "hanging_man"
    SHOOTING_STAR = "shooting_star"
    BULLISH_ENGULFING = "bullish_engulfing"
    BEARISH_ENGULFING = "bearish_engulfing"
    PIERCING_LINE = "piercing_line"
    DARK_CLOUD_COVER = "dark_cloud_cover"
    MORNING_STAR = "morning_star"
    EVENING_STAR = "evening_star"
    DOJI = "doji"
    DRAGONFLY_DOJI = "dragonfly_doji"
    GRAVESTONE_DOJI = "gravestone_doji"
    BULLISH_HARAMI = "bullish_harami"
    BEARISH_HARAMI = "bearish_harami"


class SignalPolarity(str, Enum):
    """Signal direction"""
    BULLISH = "bullish"
    BEARISH = "bearish"
    NEUTRAL = "neutral"


class SignalQuality(str, Enum):
    """Signal quality grades"""
    A = "A"  # High quality, all confirmations met
    B = "B"  # Medium quality, some confirmations
    C = "C"  # Low quality, minimal confirmations
    D = "D"  # Poor quality, reject


class ConfirmationType(str, Enum):
    """Confirmation types"""
    PRICE_ACTION = "price_action"
    VOLUME = "volume"
    VWAP = "vwap"
    TREND = "trend"
    VOLATILITY = "volatility"


class MarketRegime(str, Enum):
    """Market regime classification"""
    TRENDING_UP = "trending_up"
    TRENDING_DOWN = "trending_down"
    RANGING = "ranging"
    VOLATILE = "volatile"
    QUIET = "quiet"


class Timeframe(Enum):
    """Supported timeframes"""
    DAILY = "1d"
    MINUTE_5 = "5m"