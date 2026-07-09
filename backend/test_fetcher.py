"""
Standalone script to test and run data fetcher
"""
import logging
from data.fetcher import DataFetcher

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def main():
    print("=" * 60)
    print("  TESTING DATA FETCHER")
    print("=" * 60)
    
    # Initialize fetcher
    fetcher = DataFetcher(data_dir='data')
    
    # Test 1: Fetch single stock (1d)
    print("\n[TEST 1] Fetching RELIANCE.NS (1d, 60 days)...")
    df = fetcher.fetch_stock_data('RELIANCE.NS', timeframe='1d', days=60)
    
    if not df.empty:
        print(f"✅ SUCCESS: Downloaded {len(df)} rows")
        print(f"Columns: {df.columns.tolist()}")
        print("\nFirst 3 rows:")
        print(df.head(3))
    else:
        print("❌ FAILED: No data returned")
    
    # Test 2: Fetch all Nifty 50 (1d)
    print("\n" + "=" * 60)
    choice = input("\nFetch ALL Nifty 50 stocks? (y/n): ")
    
    if choice.lower() == 'y':
        print("\n[TEST 2] Fetching all Nifty 50 stocks (1d)...")
        results = fetcher.update_all_data(timeframe='1d', days=60)
        
        print("\n" + "=" * 60)
        print("  RESULTS")
        print("=" * 60)
        print(f"✅ Successful: {results['success']}")
        print(f"❌ Failed: {results['failed']}")
        print(f"\nSuccessful tickers:")
        for ticker in results['tickers']:
            print(f"  • {ticker}")
    
    # Test 3: List available data
    print("\n" + "=" * 60)
    print("  AVAILABLE DATA")
    print("=" * 60)
    
    available_1d = fetcher.get_available_tickers('1d')
    available_5m = fetcher.get_available_tickers('5m')
    
    print(f"\n1d data: {len(available_1d)} tickers")
    print(f"5m data: {len(available_5m)} tickers")
    
    if available_1d:
        print(f"\nSample 1d tickers: {', '.join(available_1d[:5])}")

if __name__ == '__main__':
    main()
