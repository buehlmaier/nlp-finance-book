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

# The return over five trading days after the filing became public,
# minus the market return over the same days. Timing matters: the
# window starts at the closing price of the first trading day AFTER
# the filing date. We know the day of each filing but not the time,
# and a 10-K submitted after the market closes was not yet public
# when that day's closing price was set.
def window_return(ticker, filing_date, days=5):
    p = prices[ticker].loc[prices.index > filing_date]
    return p.iloc[days] / p.iloc[0] - 1

DF['ret_5d'] = [window_return('BA', d) for d in DF['filing_date']]
DF['mkt_5d'] = [window_return('^GSPC', d) for d in DF['filing_date']]
DF['abnormal'] = DF['ret_5d'] - DF['mkt_5d']

cols = ['fiscal_year', 'net_tone', 'd_neg', 'abnormal']
print(DF[cols].to_string(index=False, float_format='{:.4f}'.format))

# Is more negative 10-K language followed by lower returns? We look
# at net tone and at the change in the negative share (d_neg), which
# the chapter argues is more informative than the level.
print('\nCorrelation with 5-day abnormal return:')
print(DF[['net_tone', 'd_neg']].corrwith(DF['abnormal']))

# Whatever the correlations above turn out to be: with ten yearly
# observations from a single firm (nine for d_neg, which has no value
# for the first filing), correlations of this size can easily arise
# by chance. In addition, Boeing announces its results in an earnings
# release before it files the 10-K, or at the latest on the same day,
# so much of the news is already public. The book's chapter on
# machine learning fundamentals treats evaluation properly; its part
# on financial applications returns to this question with a real
# cross-section of firms.
