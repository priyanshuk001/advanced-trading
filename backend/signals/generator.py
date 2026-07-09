"""
Signal Generation Engine
Orchestrates pattern detection, confirmation, and scoring
"""

import pandas as pd
from typing import List, Dict, Optional
from pathlib import Path

from core.enums import Timeframe, SignalQuality
from core.config import NIFTY_50_TICKERS, NIFTY_INDICES
from data.fetcher import MultiTimeframeFetcher
from patterns.registry import PatternRegistry
from signals.confirmation import ConfirmationEngine
from signals.scoring import SignalScorer
from backtest.database import PatternDatabase
from indicators.volatility import VolatilityIndicators
from indicators.volume import VolumeIndicators
from indicators.trend import TrendIndicators
from core.config import MarketConfig



class SignalGenerator:
    """
    Main signal generation pipeline
    """
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.fetcher = MultiTimeframeFetcher(str(data_dir))
        self.pattern_registry = PatternRegistry()
        self.confirmation_engine = {}  # One per timeframe
        self.scorer = SignalScorer()
        self.db = PatternDatabase()
    
    def generate_signals(
        self,
        timeframe: Timeframe = Timeframe.DAILY,
        tickers: Optional[List[str]] = None,
        min_quality: str = "B",
        require_confirmation: bool = True
    ) -> List[Dict]:
        """
        Generate all signals for given timeframe
        
        Args:
            timeframe: Target timeframe
            tickers: Ticker list (default: Nifty 50)
            min_quality: Minimum quality grade
            require_confirmation: Only return confirmed signals
            
        Returns:
            List of signal dictionaries
        """
        if tickers is None:
            tickers = NIFTY_50_TICKERS
        
        # Get confirmation engine for timeframe
        if timeframe not in self.confirmation_engine:
            self.confirmation_engine[timeframe] = ConfirmationEngine(timeframe)
        
        all_signals = []
        
        for ticker in tickers:
            # Load data
            timeframe_str = timeframe.value if hasattr(timeframe, 'value') else timeframe
            df = self.fetcher.load_data(ticker, timeframe_str)

            if df is None or len(df) < 50:
                continue
            
            # Calculate indicators
            df_with_indicators = self._calculate_all_indicators(df, timeframe)
            
            # Detect patterns
            ticker_signals = self._detect_patterns(
                ticker, df_with_indicators, timeframe
            )
            
            # Confirm signals
            if require_confirmation:
                ticker_signals = self._confirm_signals(
                    ticker_signals, df_with_indicators, timeframe
                )
            
            # Score signals
            ticker_signals = self._score_signals(
                ticker_signals, timeframe
            )
            
            # Filter by quality
            ticker_signals = [
                s for s in ticker_signals
                if self._quality_meets_threshold(s['quality_grade'], min_quality)
            ]
            
            all_signals.extend(ticker_signals)
        
        # Sort by quality and strength
        all_signals.sort(
            key=lambda x: (
                self._quality_to_int(x['quality_grade']),
                x['signal_strength']
            ),
            reverse=True
        )
        
        return all_signals
    
    def _calculate_all_indicators(
        self,
        df: pd.DataFrame,
        timeframe: Timeframe
    ) -> pd.DataFrame:
        """
        Calculate all required indicators
        
        Returns:
            DataFrame with indicator columns added
        """
        df = df.copy()
        
        # Volatility - FIXED: Convert enum to string
        timeframe_str = timeframe.value if isinstance(timeframe, Timeframe) else str(timeframe)
        atr_period = MarketConfig.ATR_LOOKBACK.get(timeframe_str, 14)
        df['atr'] = VolatilityIndicators.calculate_atr(df, atr_period)
        df['regime'] = VolatilityIndicators.identify_regime(df)
        
        # Volume
        df['rvol'] = VolumeIndicators.calculate_rvol(df, period=20)
        
        if timeframe != Timeframe.DAILY:
            # Intraday: Add VWAP
            df['vwap'] = VolumeIndicators.calculate_vwap(df, session_reset=True)
        
        # Trend
        df['ma5'] = TrendIndicators.calculate_sma(df['close'], 5)
        df['ma20'] = TrendIndicators.calculate_sma(df['close'], 20)
        df['ma50'] = TrendIndicators.calculate_sma(df['close'], 50)
        df['trend'] = TrendIndicators.identify_trend(df, 20, 50)
        
        return df


    def _detect_patterns(
        self,
        ticker: str,
        df: pd.DataFrame,
        timeframe: Timeframe
    ) -> List[Dict]:
        """
        Run all pattern detectors
        
        Returns:
            List of detected patterns (unconfirmed)
        """
        # Get patterns for timeframe
        patterns = self.pattern_registry.get_patterns(timeframe)
        
        # Prepare indicators dict
        indicators = {
            'atr': df['atr'],
            'rvol': df['rvol'],
            'ma20': df['ma20'],
            'ma50': df['ma50'],
            'regime': df['regime'],
            'trend': df['trend']
        }
        
        if 'vwap' in df.columns:
            indicators['vwap'] = df['vwap']
        
        signals = []
        
        # Check last N candles
        lookback = 10 if timeframe == Timeframe.DAILY else 50
        start_idx = max(50, len(df) - lookback)
        
        for idx in range(start_idx, len(df)):
            for pattern_class in patterns:
                pattern_detector = pattern_class(timeframe)
                
                result = pattern_detector.detect(df, idx, indicators)
                
                if result:
                    result['ticker'] = ticker
                    signals.append(result)
        
        return signals
    
    def _confirm_signals(
        self,
        signals: List[Dict],
        df: pd.DataFrame,
        timeframe: Timeframe
    ) -> List[Dict]:
        """
        Apply confirmation logic
        
        Returns:
            Only confirmed signals
        """
        confirmed = []
        
        for signal in signals:
            # Find signal index in df
            signal_date = pd.to_datetime(signal['date'])
            idx = df[df['date'] == signal_date].index
            
            if len(idx) == 0:
                continue
            
            idx = idx[0]
            
            # Check confirmation
            confirmed_signal = self.confirmation_engine[timeframe].wait_for_confirmation(
                signal, df, idx
            )
            
            if confirmed_signal and confirmed_signal['status'] == 'confirmed':
                confirmed.append(confirmed_signal)
        
        return confirmed
    
    def _score_signals(
        self,
        signals: List[Dict],
        timeframe: Timeframe
    ) -> List[Dict]:
        """
        Add quality scores to signals
        
        Returns:
            Signals with 'quality_grade' field
        """
        for signal in signals:
            # Get historical stats for this pattern
            historical_stats = self.db.get_pattern_stats(
                pattern=signal['pattern'],
                timeframe=timeframe.value
            )
            
            if historical_stats is None:
                # No historical data, use defaults
                historical_stats = {
                    'win_rate': 0.55,
                    'avg_return': 0.02,
                    'sample_size': 0
                }
            
            # Score signal
            grade = self.scorer.score(signal, historical_stats)
            signal['quality_grade'] = grade
            signal['historical_stats'] = historical_stats
        
        return signals
    
    def get_latest_confirmed(self, timeframe: Timeframe = Timeframe.MINUTE_5) -> Dict:
        """
        Get most recent confirmed signals (for live trading)
        
        Returns:
            Dict with timestamp and active signals
        """
        signals = self.generate_signals(
            timeframe=timeframe,
            require_confirmation=True,
            min_quality="B"
        )
        
        # Filter to last 1 hour
        now = pd.Timestamp.now()
        recent = [
            s for s in signals
            if (now - pd.to_datetime(s['date'])).total_seconds() < 3600
        ]
        
        return {
            'timestamp': now.isoformat(),
            'timeframe': timeframe.value,
            'count': len(recent),
            'data': recent
        }
    
    def _quality_meets_threshold(self, grade: str, min_grade: str) -> bool:
        """Check if quality meets minimum"""
        grades = ['A', 'B', 'C', 'D']
        return grades.index(grade) <= grades.index(min_grade)
    
    def _quality_to_int(self, grade: str) -> int:
        """Convert grade to integer for sorting"""
        return {'A': 4, 'B': 3, 'C': 2, 'D': 1}.get(grade, 0)
