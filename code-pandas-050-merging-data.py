# This Python script illustrates how to merge two datasets based on
# the nearest date, without requiring an exact match of the date. We
# show three ways to achieve this. The first two ways use the
# `pandasql` library to interface to SQL from Pandas, while the third
# way uses the `merge_asof` function from Pandas.
import pandas as pd
import numpy as np
from pandasql import sqldf
pysqldf = lambda q: sqldf(q, globals()) # Shortcut function.

# Import the stock market data and convert the date strings to
# `datetime64`.
stock = pd.read_csv('data-stock-market-extract.csv')
stock['date'] = pd.to_datetime(stock['date'])

# Same for the accounting data.
acct = pd.read_csv('data-accounting-extract.csv')
acct['datadate'] = pd.to_datetime(acct['datadate'])

# Next we define the time window during which the accounting
# information is valid. First, we wait for four months before using
# any accounting data. The reason is that in real life,
# the data is often released with a lag. For example, if a company's
# income statement is as of December 31, 2014, it is often released in
# February 2015, for example. To be on the safe side, we therefore add
# four months to `datadate`. This date corresponds to the BEGINNING
# of the time window we will use when merging.
acct['datadate'] = acct['datadate'] + np.timedelta64(121, 'D')
# Second, we let the accounting data expire after about one year. This
# date corresponds to the END of the time window we will use when
# merging.
acct['datadate2'] = acct['datadate'] + np.timedelta64(380, 'D')

# Extract a subset of the data for better illustration of the
# following merge. `PRC` is the stock price and `atq` is total assets.
stock = stock[['TICKER', 'date', 'PRC']]
acct = acct[['tic', 'datadate', 'datadate2', 'atq']]

# Inspect the data. Our GOAL in the remaining code is to add the
# accounting data to the stock market data such that `date` (from the
# stock market data) lies in the time window given by `datadate` and
# `datadate2` (from the accounting data).
stock.tail()
acct.tail()

# Here we use SQL syntax to merge the two DataFrames using a left
# join (i.e. we add accounting data to the stock market data because
# the `stock` DataFrame is mentioned to the "left" side of the `acct`
# DataFrame in the `FROM ...` part of the SQL query). The following merge could be
# done in a more memory-efficient way completely in SQL. But for
# simplicity we show this version first. `SELECT *` means to select
# all columns from the resulting merged data. In the `ON...` part, in
# order to tell SQL the DataFrame and column it should use, we add the
# DataFrame name in front of the column, separated by a dot. For
# example, `stock.TICKER` means that we are referring to the `TICKER`
# column from the `stock` DataFrame.
df1 = \
    pysqldf(
        'SELECT * ' + \
        'FROM stock LEFT JOIN acct ' + \
        'ON stock.TICKER=acct.tic AND ' + \
        'stock.date BETWEEN acct.datadate AND acct.datadate2')
# Clean up the result from the merge. PandaSQL converts `datetime64`
# to `str`. So we need to convert it back to `datetime64` here.
df1['date'] = pd.to_datetime(df1['date'])
df1['datadate'] = pd.to_datetime(df1['datadate'])
df1['datadate2'] = pd.to_datetime(df1['datadate2'])
# Let's take a look at the resulting merge. The first thing you should
# notice is that `date` is always between `datadate` and
# `datadate2`. So we were successful in adding data to the stock
# market data based on the time window specified in the accounting
# data through `datadate` (the beginning of the time window) and
# `datadate2` (the end of the window).
df1.tail()
# There's still one problem we need to solve. The merge has added ALL
# rows from the accounting data that fit the merging criteria,
# i.e. whose time window contains a `date` from the stock market
# data. So for each observation originally in the stock market data,
# we now have around FOUR observations. One for each quarter from the
# accounting data whose one-year time window between `datadate` and
# `datadate2` matches a given `date` from the stock market data. If you
# look closely at the `date` column, you will see that many dates are
# repeated.
df1.tail()
# You can look at these multiple matches from a different angle by
# counting how many matches from the accounting data we have on
# average for each Ticker-date combination. For illustration, we look
# at the `size()` of each ticker-date group and save it in the column name
# `counts`. This gives us the number of observations we have for each
# ticker and each date. Most of these values turn out to be four as
# we typically have four observations per year in the accounting data
# (i.e. four quarters). To further summarize this, we then calculate
# the mean of the `count` column for each ticker.
df1.\
    groupby(['TICKER', 'date']).\
    size().\
    to_frame(name='counts').\
    reset_index().\
    groupby('TICKER').\
    agg({'counts': 'mean'})
# To finally solve this problem of the multiple matches, we only keep
# the most recent match from the accounting data and discard all the
# others. To do that, we first need to sort by `datadate` to ensure we
# are picking the latest accounting information. (Keep in mind that
# the following code works because `groupby()` preserves the order.)
# Then we grab the latest observation in each ticker-date group using
# `tail()` and thus discard all the earlier observations.
df1 = df1.sort_values('datadate').groupby(['TICKER', 'date']).tail(1)
df1 = df1.sort_values(by=['TICKER', 'date']).reset_index(drop=True) # Cosmetics.
df1.tail()   # Inspect the data. Now there is only ONE date per ticker.
del df1['datadate2']

# The approach above works, but it is a bit clumsy. First, it might
# require a lot of memory if your data size gets larger because the
# SQL query keeps a lot of data that we don't need in the end,
# e.g. all four quarters instead of the most recent quarter. Second,
# it would be more elegant if we can perform the whole merge directly
# in SQL without having to remove some data using Pandas at the
# end. We will show how to solve these two problems next.

# The following code gives the same result, but the whole merging is
# done in SQL and it is more memory-friendly in case your dataset is
# large. The reason is that SQL has some internal optimizations it can
# perform when executing the query. (In addition, you could also
# define `datadate2` "on the fly" in SQL, although we omit this part
# here for clarity.)
# 
# Here it is important to keep in mind the order of execution of the
# SQL statements:
# 
# 1) FROM ... LEFT JOIN ... ON ... (specifies which DataFrames to use
# and the kind of join to perform),
# 
# 2) GROUP BY (specifies the grouping),
# 
# 3) SELECT (specifies which columns to select; `*` means all columns
# and `MAX(acct.datadate)` takes the maximum value of `datadate` from
# the `acct` DataFrame in each group and discards all other observations
# in the group).
df2 = \
    pysqldf(
        'SELECT *, MAX(acct.datadate) ' + \
        'FROM stock LEFT JOIN acct ' + \
        'ON stock.TICKER=acct.tic AND ' + \
        'stock.date BETWEEN acct.datadate AND acct.datadate2 ' + \
        'GROUP BY stock.TICKER, stock.date')
df2['date'] = pd.to_datetime(df2['date'])
df2['datadate'] = pd.to_datetime(df2['datadate'])
df2.drop(['MAX(acct.datadate)', 'datadate2'], axis=1, inplace=True) # Remove columns.
df2 = df2.sort_values(by=['TICKER', 'date']).reset_index(drop=True) # Cosmetics.

# Inspect the data. It should be same as with `df1`.
df2.tail()

# Check if both DataFrames are the same. They should be the same as
# both ways of merging should yield the same results.
df2.equals(df1)

# Last but not least, we can also merge both datasets directly in
# Pandas using the `merge_asof()` function of Pandas. The merging
# logic is similar to the ones we used before, however we omit using
# `datadate2` as the expiration date and instead use the `tolerance`
# argument.
stock = stock.sort_values(by=['date'])
acct = acct.sort_values(by=['datadate'])
df3 = \
    pd.merge_asof(
        stock, acct,
        left_by='TICKER', right_by='tic',
        left_on='date', right_on='datadate',
        tolerance=pd.Timedelta('380 days')).\
    sort_values(by=['TICKER', 'date']).\
    drop(['datadate2'], axis=1).\
    reset_index(drop=True)
# Check again if the result is the same as the previous one.
df3.equals(df1)
