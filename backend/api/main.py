"""
FastAPI Main Application
Multi-timeframe pattern detection API
"""

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, List
from datetime import datetime
from fastapi.responses import JSONResponse

from core.enums import Timeframe, SignalPolarity, SignalQuality
from data.fetcher import MultiTimeframeFetcher
from signals.generator import SignalGenerator
from backtest.engine import BacktestEngine

# Initialize FastAPI app
app = FastAPI(
    title="Candlestick Pattern Detection API",
    description="Production-grade multi-timeframe pattern detection for Indian markets",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Catch all exceptions"""
    import traceback
    error_detail = traceback.format_exc()
    
    print("\n" + "="*80)
    print("ERROR:")
    print(error_detail)
    print("="*80 + "\n")
    
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc), "traceback": error_detail}
    )


# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Initialize components
fetcher = MultiTimeframeFetcher()
signal_generator = SignalGenerator()
backtest_engine = BacktestEngine()

# Cache for signals
signals_cache = {
    "daily": {"signals": [], "last_updated": None},
    "5m": {"signals": [], "last_updated": None}
}


@app.get("/")
def root():
    """API root endpoint"""
    return {
        "name": "Candlestick Pattern Detection API",
        "version": "2.0.0",
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "update_data": "/data/update",
            "detect_signals": "/signals/detect",
            "live_signals": "/signals/live",
            "backtest": "/backtest/{pattern}",
            "patterns_list": "/patterns/list"
        }
    }


@app.get("/data/update")
def update_data(
    timeframe: str = Query("1d", description="Timeframe: 1d or 5m"),
    days: Optional[int] = Query(None, description="Days of data to fetch")
):
    """
    Fetch latest market data
    
    - **timeframe**: "1d" for daily, "5m" for 5-minute
    - **days**: Number of days (default: 60 for daily, 5 for 5m)
    """
    try:
        # Validate timeframe
        if timeframe not in ["1d", "5m"]:
            raise HTTPException(status_code=400, detail="Invalid timeframe. Use '1d' or '5m'")
        
        tf = Timeframe.DAILY if timeframe == "1d" else Timeframe.MINUTE_5
        
        result = fetcher.fetch_all(
            timeframe=tf,
            days=days
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/signals/detect")
def detect_signals(
    timeframe: str = Query("1d", description="Timeframe: 1d or 5m"),
    min_quality: str = Query("B", description="Minimum quality grade: A, B, C, D"),
    confirmed_only: bool = Query(True, description="Only return confirmed signals")
):
    """
    Detect candlestick patterns and generate signals
    
    - **timeframe**: "1d" or "5m"
    - **min_quality**: Minimum quality grade (A, B, C, D)
    - **confirmed_only**: Filter for confirmed signals only
    """
    try:
        # Validate inputs
        if timeframe not in ["1d", "5m"]:
            raise HTTPException(status_code=400, detail="Invalid timeframe")
        
        if min_quality not in ["A", "B", "C", "D"]:
            raise HTTPException(status_code=400, detail="Invalid quality grade")
        
        tf = Timeframe.DAILY if timeframe == "1d" else Timeframe.MINUTE_5
        
        # Generate signals
        signals = signal_generator.generate_signals(
            timeframe=tf,
            min_quality=min_quality,
            require_confirmation=confirmed_only
        )
        
        # Update cache
        cache_key = "daily" if timeframe == "1d" else "5m"
        signals_cache[cache_key] = {
            "signals": signals,
            "last_updated": datetime.now().isoformat()
        }
        
        return {
            "status": "success",
            "timeframe": timeframe,
            "total_signals": len(signals),
            "last_updated": signals_cache[cache_key]["last_updated"],
            "signals": signals
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/signals/live")
def get_live_signals():
    """
    Get live 5-minute signals (last 1 hour)
    Real-time monitoring endpoint
    """
    try:
        live_data = signal_generator.get_latest_confirmed(timeframe=Timeframe.MINUTE_5)
        
        return live_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/chart/{ticker}")
def get_chart_data(
    ticker: str,
    timeframe: str = Query("1d", description="Timeframe: 1d or 5m")
):
    """
    Get OHLCV chart data for a ticker
    
    - **ticker**: Stock symbol (e.g., RELIANCE.NS)
    - **timeframe**: "1d" or "5m"
    """
    try:
        if timeframe not in ["1d", "5m"]:
            raise HTTPException(status_code=400, detail="Invalid timeframe")
        
        tf = Timeframe.DAILY if timeframe == "1d" else Timeframe.MINUTE_5
        
        df = fetcher.load_data(ticker, tf)
        
        if df is None:
            raise HTTPException(
                status_code=404, 
                detail=f"Data not found for {ticker}. Try updating data first."
            )
        
        # Convert to dict for JSON response
        df['date'] = df['date'].astype(str)
        chart_data = df.to_dict('records')
        
        return {
            "ticker": ticker,
            "timeframe": timeframe,
            "data": chart_data,
            "total_candles": len(chart_data)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/backtest/{pattern}")
def backtest_pattern(
    pattern: str,
    timeframe: str = Query("1d", description="Timeframe: 1d or 5m")
):
    """
    Get backtested statistics for a pattern
    
    - **pattern**: Pattern name (e.g., "hammer", "bullish_engulfing")
    - **timeframe**: "1d" or "5m"
    """
    try:
        if timeframe not in ["1d", "5m"]:
            raise HTTPException(status_code=400, detail="Invalid timeframe")
        
        tf = Timeframe.DAILY if timeframe == "1d" else Timeframe.MINUTE_5
        
        stats = backtest_engine.get_pattern_stats(
            pattern=pattern,
            timeframe=tf
        )
        
        return stats
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/patterns/list")
def list_patterns():
    """
    Get list of all available patterns
    """
    from patterns.registry import PatternRegistry
    
    registry = PatternRegistry()
    patterns = registry.get_all_pattern_names()
    
    return {
        "daily_patterns": patterns.get("daily", []),
        "intraday_patterns": patterns.get("intraday", [])
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
