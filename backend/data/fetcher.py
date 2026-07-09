import pandas as pd
import logging
from pathlib import Path
from typing import Optional, List
import time
from yahooquery import Ticker

logger = logging.getLogger(__name__)


class MultiTimeframeFetcher:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True, parents=True)

        # Create timeframe folders
        (self.data_dir / "1d").mkdir(exist_ok=True, parents=True)
        (self.data_dir / "5m").mkdir(exist_ok=True, parents=True)

        self.max_retries = 3
        self.delay_between_requests = 2  # seconds

        # Nifty 50 stocks
        self.nifty50_tickers = [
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

        # Indices
        self.indices = ["^NSEI", "^NSEBANK"]

    def fetch_stock_data(
        self, ticker: str, timeframe: str = "1d", days: int = 60
    ) -> pd.DataFrame:
        """Fetch stock data using yahooquery"""

        if timeframe not in ["1d", "5m"]:
            raise ValueError("Only '1d' and '5m' timeframes are supported")

        if timeframe == "1d":
            period = f"{days}d"
            interval = "1d"
        else:
            period = "7d"
            interval = "5m"

        for attempt in range(1, self.max_retries + 1):
            try:
                if attempt > 1:
                    time.sleep(self.delay_between_requests)

                logger.info(
                    f"Downloading {ticker} ({timeframe}) "
                    f"[attempt {attempt}/{self.max_retries}]"
                )

                t = Ticker(ticker, asynchronous=False)
                df = t.history(period=period, interval=interval)

                if df is None or df.empty:
                    logger.warning(f"{ticker}: Empty data")
                    continue

                # yahooquery returns MultiIndex → flatten
                if isinstance(df.index, pd.MultiIndex):
                    df = df.reset_index()

                # Standardize datetime column
                if "date" in df.columns:
                    df.rename(columns={"date": "Date"}, inplace=True)

                df["Date"] = pd.to_datetime(df["Date"], utc=True).dt.tz_localize(None)
                df = df.sort_values("Date")

                # Keep only OHLCV (clean)
                keep_cols = [
                    "Date", "open", "high", "low", "close", "adjclose", "volume"
                ]
                df = df[[c for c in keep_cols if c in df.columns]]

                # Rename to standard format
                df.rename(
                    columns={
                        "open": "Open",
                        "high": "High",
                        "low": "Low",
                        "close": "Close",
                        "adjclose": "Adj Close",
                        "volume": "Volume",
                    },
                    inplace=True,
                )

                file_path = self.data_dir / timeframe / f"{ticker}_{timeframe}.csv"
                df.to_csv(file_path, index=False)

                logger.info(f"✓ {ticker}: Saved {len(df)} rows")
                return df

            except Exception as e:
                logger.error(f"{ticker}: Error → {e}")

        logger.warning(f"✗ {ticker}: Failed after {self.max_retries} attempts")
        return pd.DataFrame()

    
    def load_data(self, ticker: str, timeframe: str = "1d") -> Optional[pd.DataFrame]:
        """Load data from local CSV"""
    
        # Convert enum to string if needed
        if hasattr(timeframe, 'value'):
            timeframe = timeframe.value
    
        # Ensure timeframe is just "1d" or "5m"
        if "." in str(timeframe):
            timeframe = "1d" if "DAILY" in str(timeframe) else "5m"
        
        file_path = self.data_dir / timeframe / f"{ticker}_{timeframe}.csv"
        
        if not file_path.exists():
            logger.warning(f"Data not found: {file_path}")
            return None
        try:
            df = pd.read_csv(file_path)
            
            # Standardize column names to lowercase
            df.columns = df.columns.str.lower()
            
            # Parse datetime column
            date_col = 'date' if 'date' in df.columns else 'datetime'
            if date_col in df.columns:
                df[date_col] = pd.to_datetime(df[date_col])
                df = df.sort_values(date_col)
        
            return df
    
        except Exception as e:
            logger.error(f"Error loading {file_path}: {e}")
            return None

    def update_all_data(self, timeframe: str = "1d", days: int = 60) -> dict:
        """Update data for all tickers"""

        tickers = self.nifty50_tickers + self.indices

        logger.info(f"Fetching {len(tickers)} tickers ({timeframe}, {days} days)")

        results = {"success": 0, "failed": 0, "tickers": []}

        for ticker in tickers:
            df = self.fetch_stock_data(ticker, timeframe, days)
            if not df.empty:
                results["success"] += 1
                results["tickers"].append(ticker)
            else:
                results["failed"] += 1

        logger.info(
            f"✓ Success: {results['success']} | ✗ Failed: {results['failed']}"
        )
        return results

    def get_available_tickers(self, timeframe: str = "1d") -> List[str]:
        """Get list of tickers with available data"""

        timeframe_dir = self.data_dir / timeframe
        if not timeframe_dir.exists():
            return []

        return sorted(
            f.stem.replace(f"_{timeframe}", "")
            for f in timeframe_dir.glob(f"*_{timeframe}.csv")
        )
