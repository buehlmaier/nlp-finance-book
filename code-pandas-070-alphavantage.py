# This script illustrates downloading financial data from
# AlphaVantage.

# Your AlphaVantage key. In order to download the data, you can get
# a key directly from the AlphaVantage website for free. The key
# 'demo' only works for the first part of this script (the part that
# uses just Pandas).
mykey = 'demo'
# If you would like to save your API key in a text file (e.g. for
# several of your scripts to use), you can read it as follows:
# with open('../code-API-key-alphavantage.txt', 'r') as f:
#     mykey = f.read().strip()

# Specify the stock ticker here. You can also get data from stock
# markets around the world. For example, 'TITAN.BSE' is Titan at
# the Bombay Stock Exchange (BSE) and 'AI.PA' is Air Liquide at the
# Paris stock exchange (PA). Stock index tickers (e.g. DJI or INX)
# return no data. Use a fund that tracks the index instead, e.g.
# 'SPY' for the S&P 500.
myticker = 'MSFT'

import matplotlib.pyplot as plt
import pandas as pd

# Here we manually download some data from AlphaVantage, using only
# the Pandas package.
df = \
    pd.read_csv(
        'https://www.alphavantage.co/query?' + \
        'function=TIME_SERIES_DAILY&' +\
        'symbol=' + myticker + \
        '&apikey=' + mykey + \
        '&datatype=csv')
# Take a look at the data we just downloaded. Keep in mind that
# AlphaVantage gives you the raw data sorted DESCENDINGLY based on the
# timestamp.
df.head()
df.sort_values(by='timestamp', inplace=True) # Sort by `timestamp`.
df.reset_index(drop=True, inplace=True) # Reset the index to 0,1,2,3...
df.timestamp = pd.to_datetime(df.timestamp).dt.date # Convert to datetime and discard time.
# Plot the closing price (the free tier has no adjusted close).
df.plot(x='timestamp', y='close')
plt.title(myticker + ' Stock Price')
plt.show()

# Calculate stock return.
df['L_close'] = df.close.shift() # Lag the closing price.
df['RET'] = df.close / df.L_close - 1 # Calculate stock index return.
df.dropna(inplace=True)        # Drop missing data.
df.reset_index(drop=True, inplace=True) # Reset the index to 0,1,2,3...

# Cut returns into low (0), medium (1), and high (2) returns based on
# quantiles.
df['q_RET'] = pd.qcut(df.RET, 3, labels=False)
df[df.q_RET == 2].head()        # Show examples of high returns.
df[df.q_RET == 2].RET.mean()    # Mean return of high quantile.



from pprint import pprint       # For pretty printing.
import time
# Here we import a bunch of things from the `alpha_vantage`
# package. Depending on what you want to download, you just need some
# of these imports.
from alpha_vantage.timeseries import TimeSeries
from alpha_vantage.techindicators import TechIndicators
from alpha_vantage.cryptocurrencies import CryptoCurrencies
from alpha_vantage.foreignexchange import ForeignExchange


# You can get the data in JSON format if you like. However, most of
# the time it is better to ask for a Pandas DataFrame as we do in the
# remaining examples.
ts = TimeSeries(key=mykey)      # In JSON by default.
data, meta_data = ts.get_daily(symbol=myticker)
pprint(data)
time.sleep(1)       # A free key allows only one request per second.

# Here we request a Pandas DataFrame, which often is more convenient
# to work with.
ts = TimeSeries(key=mykey, output_format='pandas')
# Get object with data and another with the call's metadata. By
# default, it just returns the last 100 trading days. The whole
# history (`outputsize='full'`) needs a paid key.
data, meta_data = ts.get_daily(symbol=myticker)
# Plot the data.
data['4. close'].plot()
plt.title('Times Series for ' + myticker)
plt.show()

# Example of technical analysis: Bollinger Bands.
ti = TechIndicators(key=mykey, output_format='pandas')
data, meta_data = ti.get_bbands(symbol=myticker, time_period=20)
# Newest rows come first: the first 252 rows are the last year.
data.head(252).plot()
plt.title('BBbands indicator for ' + myticker)
plt.show()

# Crypto currencies.
cc = CryptoCurrencies(key=mykey, output_format='pandas')
data, meta_data = \
    cc.\
    get_digital_currency_daily(
        symbol='BTC',
        market='EUR')
data['4. close'].plot(logy=True)
plt.title('Daily Value for Bitcoin (BTC) in EUR')
plt.grid()
plt.tight_layout()
plt.show()

# Foreign exchange data is only available as JSON format (not in CSV
# or Pandas format). There's also no metadata in this call, so we just
# use a placeholder `_`.
cc = ForeignExchange(key=mykey)
data, _ = \
    cc.\
    get_currency_exchange_rate(
        from_currency='EUR',
        to_currency='USD')
pprint(data)
