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
    # The files are stored as UTF-8. We say so explicitly, as Python
    # on Windows may assume another encoding.
    with open(filename, encoding='utf-8') as f:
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

# Reading the table: a jump in the negative or uncertainty share is a
# reason to open the filing and read what changed. It does not prove
# that the business has deteriorated.

# Save the scores; the next script links them to stock returns.
DF.to_csv('data-10K-BA-sentiment.csv')

# How much of this language is carried over from one filing to the
# next? Split each filing into sentences and replace every number by
# '#', so that a sentence also counts as repeated if only its figures
# changed. Then compute the share of uncertainty words (and of
# negative words) that sit in sentences which already appeared, word
# for word, in the previous year's filing.
def sentences(filename):
    with open(filename, encoding='utf-8') as f:
        text = re.sub(r'\d+', '#', f.read().lower())
    return [' '.join(s.split())
            for s in re.split(r'(?<=\.)\s', text)]

def repeated_share(words, current, previous):
    total = repeated = 0
    for s in current:
        n = sum(t in words for t in re.findall('[a-z]+', s))
        total += n
        if s in previous:
            repeated += n
    return repeated / total

print('\nShare of words in sentences repeated from the previous filing:')
print('fiscal_year   uncertainty   negative')
previous = None
for filename in sorted(glob.glob('data-10K-BA-*.txt')):
    current = sentences(filename)
    if previous is not None:
        print(f'{filename[-8:-4]:>11}'
              f'{repeated_share(lm_unc, current, previous):14.2f}'
              f'{repeated_share(lm_neg, current, previous):11.2f}')
    previous = set(current)
