from yahooquery import Ticker
t = Ticker("RELIANCE.NS")
df = t.history(period="60d", interval="1d")
print(df.head())
