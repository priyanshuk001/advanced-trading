"""
Pydantic Models for API Request/Response
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime
from core.enums import Timeframe, SignalPolarity, SignalQuality


class SignalResponse(BaseModel):
    """Signal response model"""
    ticker: str
    pattern: str
    polarity: str
    date: str
    timeframe: str
    signal_strength: float = Field(ge=0, le=1)
    quality_grade: str
    status: str
    entry_price: Optional[float] = None
    stop_loss: Optional[float] = None
    targets: Optional[Dict[str, float]] = None
    confirmations: Dict[str, bool]
    historical_stats: Optional[Dict] = None


class DetectRequest(BaseModel):
    """Pattern detection request"""
    timeframe: Timeframe = Timeframe.DAILY
    tickers: Optional[List[str]] = None
    min_quality: str = "B"
    confirmed_only: bool = True


class BacktestRequest(BaseModel):
    """Backtest request"""
    pattern: str
    timeframe: Timeframe = Timeframe.DAILY
    start_date: Optional[str] = None
    end_date: Optional[str] = None
