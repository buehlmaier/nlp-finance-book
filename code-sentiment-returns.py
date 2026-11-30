# Link the 10-K sentiment scores to stock returns around the filing
# dates. With ten observations this cannot establish predictability -
# the point is the workflow: event dates, a return window, a market
# adjustment, and an honest look at the result. Run the download and
# monitoring scripts first.
import os
import pandas as pd

scores = pd.read_csv('data-10K-BA-sentiment.csv')
index = pd.read_csv('data-10K-BA-index.csv',
                    parse_dates=['filing_date'])
DF = scores.merge(index[['fiscal_year', 'filing_date']],
                  on='fiscal_year')

# Daily prices for Boeing and the S&P 500. The companion code ships
# the saved CSV so the numbers in the book stay reproducible even if
# the data source changes; delete the file to force a fresh download.
if os.path.exists('data-prices-BA-SP500.csv'):
    prices = pd.read_csv('data-prices-BA-SP500.csv',
                         index_col=0, parse_dates=True)
else:
    import yfinance as yf
    prices = yf.download(['BA', '^GSPC'], start='2016-12-01',
                         end='2026-03-01', auto_adjust=True)['Close']
    prices.to_csv('data-prices-BA-SP500.csv')

# The return over the five trading days after the filing became
# public, minus the market return over the same window. Timing
# matters: we enter at the first close STRICTLY AFTER the filing
# date. A 10-K submitted after the market closes is not public at
# that day's close, so with only the filing date available the next
# trading day's close is the conservative entry point.
def window_return(ticker, filing_date, days=5):
    p = prices[ticker].loc[prices.index > filing_date]
    return p.iloc[days] / p.iloc[0] - 1

DF['ret_5d'] = [window_return('BA', d) for d in DF['filing_date']]
DF['mkt_5d'] = [window_return('^GSPC', d) for d in DF['filing_date']]
DF['abnormal'] = DF['ret_5d'] - DF['mkt_5d']

cols = ['fiscal_year', 'net_tone', 'd_neg', 'abnormal']
print(DF[cols].to_string(index=False, float_format='{:.4f}'.format))

# Is more negative 10-K language associated with lower announcement
# returns? The change in the negative share (d_neg) is the natural
# signal: levels of negativity are sticky, changes carry the news.
print('\nCorrelation with 5-day abnormal return:')
print(DF[['net_tone', 'd_neg']].corrwith(DF['abnormal']))

# Whatever the correlations above turn out to be: n = 10 annual
# observations from a single firm cannot distinguish signal from
# luck. In addition, Boeing (like most firms) announces its results
# in an earnings release before it files the 10-K, or at the latest
# on the same day, so much of the news is already public. The book's
# chapter on machine learning fundamentals treats evaluation
# properly; its part on financial applications returns to this
# question with a real cross-section of firms.
