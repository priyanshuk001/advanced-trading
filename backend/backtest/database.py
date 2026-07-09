"""
Pattern Database
SQLite-based storage for backtesting results
"""

import sqlite3
import pandas as pd
from typing import Dict, List, Optional
from pathlib import Path
from datetime import datetime


class PatternDatabase:
    """
    Database for storing and analyzing pattern performance
    """
    
    def __init__(self, db_path: str = "data/patterns.db"):
        """
        Initialize database connection
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._create_tables()
    
    def _create_tables(self):
        """Create database tables if they don't exist"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # Pattern signals table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS signals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticker TEXT NOT NULL,
                pattern TEXT NOT NULL,
                timeframe TEXT NOT NULL,
                signal_date TEXT NOT NULL,
                entry_date TEXT,
                entry_price REAL,
                exit_date TEXT,
                exit_price REAL,
                exit_reason TEXT,
                quantity INTEGER,
                pnl REAL,
                return_pct REAL,
                win INTEGER,
                signal_strength REAL,
                quality_grade TEXT,
                return_1bar REAL,
                return_3bar REAL,
                return_5bar REAL,
                return_10bar REAL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
    
    def insert_signal(self, signal_data: Dict):
        """
        Insert a signal into the database
        
        Args:
            signal_data: Dictionary containing signal information
        """
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO signals (
                ticker, pattern, timeframe, signal_date, entry_date,
                entry_price, exit_date, exit_price, exit_reason,
                quantity, pnl, return_pct, win, signal_strength,
                quality_grade, return_1bar, return_3bar, return_5bar, return_10bar
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            signal_data.get('ticker'),
            signal_data.get('pattern'),
            signal_data.get('timeframe'),
            signal_data.get('signal_date'),
            signal_data.get('entry_date'),
            signal_data.get('entry_price'),
            signal_data.get('exit_date'),
            signal_data.get('exit_price'),
            signal_data.get('exit_reason'),
            signal_data.get('quantity'),
            signal_data.get('pnl'),
            signal_data.get('return_pct'),
            1 if signal_data.get('win') else 0,
            signal_data.get('signal_strength'),
            signal_data.get('quality_grade'),
            signal_data.get('return_1bar'),
            signal_data.get('return_3bar'),
            signal_data.get('return_5bar'),
            signal_data.get('return_10bar')
        ))
        
        conn.commit()
        conn.close()
    
    def get_pattern_stats(
        self, 
        pattern: str, 
        timeframe: str,
        min_samples: int = 30
    ) -> Optional[Dict]:
        """
        Get statistical performance for a pattern
        
        Args:
            pattern: Pattern name
            timeframe: Timeframe string
            min_samples: Minimum number of samples required
            
        Returns:
            Dictionary with statistics or None if insufficient data
        """
        conn = sqlite3.connect(str(self.db_path))
        
        query = """
            SELECT 
                COUNT(*) as total_signals,
                SUM(win) as wins,
                AVG(return_pct) as avg_return,
                AVG(CASE WHEN win = 1 THEN return_pct END) as avg_win,
                AVG(CASE WHEN win = 0 THEN return_pct END) as avg_loss,
                AVG(return_1bar) as avg_1bar,
                AVG(return_3bar) as avg_3bar,
                AVG(return_5bar) as avg_5bar,
                AVG(return_10bar) as avg_10bar,
                SUM(pnl) as total_pnl
            FROM signals
            WHERE pattern = ? AND timeframe = ?
        """
        
        df = pd.read_sql_query(query, conn, params=(pattern, timeframe))
        conn.close()
        
        if df['total_signals'].iloc[0] < min_samples:
            return None
        
        total = df['total_signals'].iloc[0]
        wins = df['wins'].iloc[0] or 0
        
        return {
            'pattern': pattern,
            'timeframe': timeframe,
            'sample_size': int(total),
            'win_rate': wins / total if total > 0 else 0,
            'avg_return': df['avg_return'].iloc[0] or 0,
            'avg_win': df['avg_win'].iloc[0] or 0,
            'avg_loss': df['avg_loss'].iloc[0] or 0,
            'expectancy': (wins / total * (df['avg_win'].iloc[0] or 0)) + 
                         ((total - wins) / total * (df['avg_loss'].iloc[0] or 0)),
            'total_pnl': df['total_pnl'].iloc[0] or 0,
            'forward_returns': {
                '1bar': df['avg_1bar'].iloc[0] or 0,
                '3bar': df['avg_3bar'].iloc[0] or 0,
                '5bar': df['avg_5bar'].iloc[0] or 0,
                '10bar': df['avg_10bar'].iloc[0] or 0,
            }
        }
    
    def get_all_patterns(self) -> List[str]:
        """Get list of all patterns in database"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute("SELECT DISTINCT pattern FROM signals")
        patterns = [row[0] for row in cursor.fetchall()]
        
        conn.close()
        return patterns
    
    def clear_database(self):
        """Delete all records (use with caution!)"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        cursor.execute("DELETE FROM signals")
        conn.commit()
        conn.close()
