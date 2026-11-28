# To reshape the way your data looks like, you can use the melt/pivot
# methods as well as the similar stack/unstack methods. We will focus
# on melt/pivot in the examples below.
 
import pandas as pd
import numpy as np
df = pd.read_csv('data-stock-market-extract.csv')
df['date'] = pd.to_datetime(df['date'])

# In the first example, we pivot (unstack) `df` to put the returns of
# each stock ticker in a separate column. Afterwards we partially
# revert the previous pivot by melting (stacking) the stock returns
# into their previous shape.
pivot_df = \
    df.\
    pivot(
        index='date',
        columns='TICKER',
        values='RET').\
    reset_index()
print(pivot_df)
pivot_df.melt(id_vars=['date'])
 
# In the second example we first melt (stack) and then pivot (unstack)
# the DataFrame.
melted_df = df.melt(id_vars=['TICKER', 'date'])
print(melted_df)
# Reverse the previous `melt()`.
melted_df.\
    pivot(
        index=['TICKER', 'date'],
        columns='variable',
        values='value').\
    reset_index()

# For each stock, compute the means of each variable.
melted_df.\
    groupby(['TICKER', 'variable']).\
    mean()                      # Alternatively: `agg('mean')`
# Of course this could have been done directly with `df` as well, for
# example:
df.groupby('TICKER').mean()
# We just wanted to show an example computation you could do on the
# melted DataFrame `melted_df`.
