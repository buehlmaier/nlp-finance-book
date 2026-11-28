# Disclosure monitoring: score ten years of Boeing 10-Ks with the
# Loughran-McDonald dictionary and watch the language change through
# the 737 MAX groundings (fiscal year 2019) and the pandemic. Run
# code-sentiment-LM-dictionary.py and code-sentiment-10K-download.py
# first.
import glob
import re
import pandas as pd
from collections import Counter

LM = pd.read_csv('data-LM-master-dictionary.csv')
lm_neg = set(LM.loc[LM['Negative'] > 0, 'Word'].str.lower())
lm_pos = set(LM.loc[LM['Positive'] > 0, 'Word'].str.lower())
lm_unc = set(LM.loc[LM['Uncertainty'] > 0, 'Word'].str.lower())

rows = []
for filename in sorted(glob.glob('data-10K-BA-*.txt')):
    fiscal_year = int(filename[-8:-4])
    with open(filename) as f:
        tokens = re.findall('[a-z]+', f.read().lower())
    counts = Counter(tokens)
    N = len(tokens)
    n_pos = sum(counts[w] for w in lm_pos & counts.keys())
    n_neg = sum(counts[w] for w in lm_neg & counts.keys())
    n_unc = sum(counts[w] for w in lm_unc & counts.keys())
    rows.append({'fiscal_year': fiscal_year,
                 'words': N,
                 'neg_share': n_neg / N,
                 'pos_share': n_pos / N,
                 'net_tone': (n_pos - n_neg) / N,
                 'unc_share': n_unc / N})

DF = pd.DataFrame(rows).set_index('fiscal_year')

# The change against the previous filing is the most useful column
# for monitoring: it flags the year in which the language turned.
DF['d_neg'] = DF['neg_share'].diff()

pd.set_option('display.float_format', '{:.4f}'.format)
print(DF)

# Save the scores; the next script links them to stock returns.
DF.to_csv('data-10K-BA-sentiment.csv')

# Reading the table: a jump in the negative or uncertainty share is a
# reason to open the filing and read what changed - it is a screening
# signal, not by itself proof that fundamentals deteriorated.
