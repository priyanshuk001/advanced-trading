"""
Market Configuration and Constants
Indian Market Specific Settings
"""

from enum import Enum
from datetime import time


class Timeframe(str, Enum):
    """Supported timeframes"""
    DAILY = "1d"
    MINUTE_5 = "5m"
    MINUTE_15 = "15m"
    MINUTE_30 = "30m"
    HOUR_1 = "1h"


class MarketConfig:
    """NSE/BSE Market Configuration"""
    
    # Trading Hours (IST)
    MARKET_OPEN = time(9, 15)
    MARKET_CLOSE = time(15, 30)
    
    # Opening range
    OPENING_RANGE_MINUTES = 15
    
    # Avoid trading zones (5m)
    AVOID_FIRST_MINUTES = 15  # 9:15 - 9:30
    AVOID_LAST_MINUTES = 15   # 3:15 - 3:30
    
    # Minimum data requirements
    MIN_DAILY_CANDLES = 50
    MIN_5M_CANDLES = 100
    
    # Volatility multipliers (supports both string and enum keys)
    ATR_LOOKBACK = {
        # String keys
        "1d": 14,
        "5m": 20,
        "15m": 20,
        "1h": 14,
        # Enum keys (for backward compatibility)
        Timeframe.DAILY: 14,
        Timeframe.MINUTE_5: 20,
        Timeframe.MINUTE_15: 20,
        Timeframe.HOUR_1: 14
    }
    
    # Transaction costs (bps)
    SLIPPAGE_BPS = 5
    BROKERAGE_BPS = 3
    
    # Risk parameters
    MAX_POSITION_SIZE = 0.02  # 2% of portfolio
    MAX_INTRADAY_DRAWDOWN = 0.03  # 3%
    
    # Pattern thresholds (percentile-based)
    BODY_STRENGTH_THRESHOLD = 0.60  # 60th percentile
    SHADOW_STRENGTH_THRESHOLD = 0.70
    VOLUME_SURGE_THRESHOLD = 1.5  # 1.5x average
    
    # ========================================
    # Helper Methods
    # ========================================
    @classmethod
    def get_atr_period(cls, timeframe) -> int:
        """Get ATR lookback period (handles string or enum)"""
        if hasattr(timeframe, 'value'):
            timeframe = timeframe.value
        return cls.ATR_LOOKBACK.get(timeframe, 14)
    
    @classmethod
    def is_market_hours(cls) -> bool:
        """Check if current time is within market hours"""
        from datetime import datetime
        now = datetime.now().time()
        return cls.MARKET_OPEN <= now <= cls.MARKET_CLOSE


class TradingSession:
    """Session definitions"""
    OPENING = "opening"  # 9:15 - 9:30
    MORNING = "morning"  # 9:30 - 12:00
    AFTERNOON = "afternoon"  # 12:00 - 15:15
    CLOSING = "closing"  # 15:15 - 15:30


# Nifty 50 constituents
NIFTY_50_TICKERS = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS",
    "HINDUNILVR.NS", "ITC.NS", "SBIN.NS", "BHARTIARTL.NS", "KOTAKBANK.NS",
    "LT.NS", "AXISBANK.NS", "ASIANPAINT.NS", "MARUTI.NS", "SUNPHARMA.NS",
    "TITAN.NS", "BAJFINANCE.NS", "ULTRACEMCO.NS", "NESTLEIND.NS", "WIPRO.NS",
    "HCLTECH.NS", "ONGC.NS", "NTPC.NS", "POWERGRID.NS", "TATAMOTORS.NS",
    "BAJAJFINSV.NS", "M&M.NS", "TECHM.NS", "ADANIPORTS.NS", "COALINDIA.NS",
    "TATASTEEL.NS", "HINDALCO.NS", "JSWSTEEL.NS", "INDUSINDBK.NS", "DRREDDY.NS",
    "CIPLA.NS", "APOLLOHOSP.NS", "DIVISLAB.NS", "EICHERMOT.NS", "HEROMOTOCO.NS",
    "GRASIM.NS", "BRITANNIA.NS", "SHREECEM.NS", "TATACONSUM.NS", "BPCL.NS",
    "UPL.NS", "ADANIENT.NS", "BAJAJ-AUTO.NS", "SBILIFE.NS", "HDFCLIFE.NS"
]

NIFTY_INDICES = ["^NSEI", "^NSEBANK"]
