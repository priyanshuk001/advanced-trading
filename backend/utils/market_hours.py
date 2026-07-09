"""
Indian Market Hours Utilities
NSE trading session management
"""

import pandas as pd
from datetime import time
from core.config import MarketConfig


class MarketHours:
    """NSE market hours utilities"""
    
    def __init__(self):
        self.market_open = MarketConfig.MARKET_OPEN
        self.market_close = MarketConfig.MARKET_CLOSE
    
    def is_market_hours(self, timestamp: pd.Timestamp) -> bool:
        """
        Check if timestamp is within market hours
        
        Args:
            timestamp: Datetime to check
            
        Returns:
            True if within trading hours
        """
        t = timestamp.time()
        return self.market_open <= t <= self.market_close
    
    def filter_market_hours(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Filter dataframe to only market hours
        
        Args:
            df: DataFrame with 'date' datetime column
            
        Returns:
            Filtered dataframe
        """
        if 'date' not in df.columns:
            return df
        
        # Ensure datetime type
        if not pd.api.types.is_datetime64_any_dtype(df['date']):
            df['date'] = pd.to_datetime(df['date'])
        
        # Filter
        mask = df['date'].apply(self.is_market_hours)
        return df[mask].reset_index(drop=True)
    
    def get_session(self, timestamp: pd.Timestamp) -> str:
        """
        Get trading session for timestamp
        
        Returns:
            'opening', 'morning', 'afternoon', or 'closing'
        """
        t = timestamp.time()
        
        if time(9, 15) <= t < time(9, 30):
            return 'opening'
        elif time(9, 30) <= t < time(12, 0):
            return 'morning'
        elif time(12, 0) <= t < time(15, 15):
            return 'afternoon'
        elif time(15, 15) <= t <= time(15, 30):
            return 'closing'
        else:
            return 'closed'
