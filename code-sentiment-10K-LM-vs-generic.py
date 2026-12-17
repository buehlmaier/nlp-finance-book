# Score a real annual report (Boeing's most recent 10-K) with a
# generic sentiment dictionary and with the finance-specific
# Loughran-McDonald dictionary, and see how much the two disagree.
# Run code-sentiment-LM-dictionary.py and
# code-sentiment-10K-download.py first.
import os
import re
import pandas as pd
from collections import Counter

# The file is stored as UTF-8. We say so explicitly, as Python on
# Windows may assume another encoding.
with open('data-10K-BA-2025.txt', encoding='utf-8') as f:
    text = f.read()

# Tokenize the way Loughran and McDonald do: lowercase the text and
# take every unbroken run of letters as one token. Note what we
# deliberately do NOT do here: no stop word removal, no stemming.
# For dictionary-based sentiment the dictionary itself decides which
# words matter, and stemming would destroy the match between
# document words and dictionary words.
tokens = re.findall('[a-z]+', text.lower())
counts = Counter(tokens)
N = len(tokens)
print(f'{N} tokens in the document')

# Loughran-McDonald word lists, as saved by
# code-sentiment-LM-dictionary.py.
LM = pd.read_csv('data-LM-master-dictionary.csv')
lm_neg = set(LM.loc[LM['Negative'] > 0, 'Word'].str.lower())
lm_pos = set(LM.loc[LM['Positive'] > 0, 'Word'].str.lower())
lm_unc = set(LM.loc[LM['Uncertainty'] > 0, 'Word'].str.lower())

# The generic baseline: the Harvard General Inquirer "Harvard-IV"
# word lists, the very dictionary whose use on 10-Ks Loughran and
# McDonald (2011) criticize. The pysentiment2 package ships the
# original spreadsheet, so we can read it with pandas. We bypass the
# package's scoring API on purpose: it tokenizes and stems internally
# and returns only aggregate scores, but the analysis below needs the
# raw word sets to see WHICH words the two dictionaries disagree on.
# Entries with a '#' mark multiple senses of the same word
# ('ABOUT#1', 'ABOUT#2'); we strip the suffix and keep one copy of
# each word.
import pysentiment2
hiv4_file = os.path.join(os.path.dirname(pysentiment2.__file__),
                         'static', 'HIV-4.csv')
HIV4 = pd.read_csv(hiv4_file, low_memory=False)
words = HIV4['Entry'].astype(str).str.split('#').str[0].str.lower()
h4_neg = set(words[HIV4['Negativ'].notna()])
h4_pos = set(words[HIV4['Positiv'].notna()])
print(f'Harvard-IV: {len(h4_neg)} negative, '
      f'{len(h4_pos)} positive words')

# Count matched word occurrences and compute, for each dictionary,
# the measures defined in the text: positive and negative shares, net
# tone, sentiment balance, and coverage.
print(f'{"":14}{"pos. share":>12}{"neg. share":>12}{"net tone":>12}'
      f'{"balance":>12}{"coverage":>12}')
for name, pos_set, neg_set in [('Harvard-IV', h4_pos, h4_neg),
                               ('Loughran-McD', lm_pos, lm_neg)]:
    n_pos = sum(counts[w] for w in pos_set & counts.keys())
    n_neg = sum(counts[w] for w in neg_set & counts.keys())
    print(f'{name:14}{n_pos / N:12.4f}{n_neg / N:12.4f}'
          f'{(n_pos - n_neg) / N:12.4f}'
          f'{(n_pos - n_neg) / (n_pos + n_neg):12.4f}'
          f'{(n_pos + n_neg) / N:12.4f}')

# The Loughran-McDonald dictionary measures more than sentiment; its
# uncertainty category is a separate dimension.
n_unc = sum(counts[w] for w in lm_unc & counts.keys())
print(f'L-M uncertainty share: {n_unc / N:.4f}')

# For comparison, the AFINN score from earlier in the chapter. AFINN
# sums word scores from -5 to +5, so we divide by the number of tokens
# to get the average score per token.
from afinn import Afinn
print(f'AFINN score per token: {Afinn().score(text) / N:.4f}')

# Where does the disagreement come from? List the most frequent words
# in the document that Harvard-IV counts as negative but
# Loughran-McDonald, having read thousands of 10-Ks, does not.
disputed = (h4_neg - lm_neg) & counts.keys()
top = sorted(disputed, key=counts.get, reverse=True)[:15]
print('\nTop Harvard-IV "negative" words that L-M does not count:')
for w in top:
    print(f'{w:15}{counts[w]:6}')

# And how much of the Harvard-IV negative count do these
# misclassified words make up?
n_h4neg = sum(counts[w] for w in h4_neg & counts.keys())
n_disputed = sum(counts[w] for w in disputed)
print(f'\n{n_disputed / n_h4neg:.0%} of Harvard-IV negative hits are '
      f'words the L-M dictionary does not consider negative.')

# The same calculation on the positive side explains why the generic
# score ends up positive: most of its "positive" hits are ordinary
# business vocabulary that L-M does not treat as sentiment.
disputed_pos = (h4_pos - lm_pos) & counts.keys()
n_h4pos = sum(counts[w] for w in h4_pos & counts.keys())
n_disputed_pos = sum(counts[w] for w in disputed_pos)
print(f'{n_disputed_pos / n_h4pos:.0%} of Harvard-IV positive hits are '
      f'words the L-M dictionary does not consider positive.')

# The most frequent of these disputed "positive" words.
top_pos = sorted(disputed_pos, key=counts.get, reverse=True)[:5]
print('\nTop Harvard-IV "positive" words that L-M does not count:')
for w in top_pos:
    print(f'{w:15}{counts[w]:6}')
