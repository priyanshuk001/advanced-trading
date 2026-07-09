"""
Quick Start Script
Run this to start the backend server
"""

import uvicorn
import os
import sys

# Add backend to Python path
sys.path.insert(0, os.path.dirname(__file__))

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 Starting Candlestick Pattern Detection Backend")
    print("=" * 60)
    print()
    print("📍 API Documentation: http://localhost:8000/docs")
    print("📍 Alternative Docs:  http://localhost:8000/redoc")
    print()
    print("Press CTRL+C to stop the server")
    print("=" * 60)
    print()
    
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload on code changes
        log_level="info"
    )
