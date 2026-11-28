# When the monitoring table flags a year, the next step is to look
# inside the filings: which words drove the jump in the negative
# share, and in what context do they appear? Here we compare Boeing's
# calm fiscal year 2018 with the crisis year 2020. Run
# code-sentiment-LM-dictionary.py and code-sentiment-10K-download.py
# first.
import re
import pandas as pd
from collections import Counter

LM = pd.read_csv('data-LM-master-dictionary.csv')
lm_neg = set(LM.loc[LM['Negative'] > 0, 'Word'].str.lower())

BEFORE, AFTER = 2018, 2020

# Count each negative word's occurrences per 10,000 words, so the
# two filings are comparable despite their different lengths.
rate = {}
text = {}
for year in (BEFORE, AFTER):
    with open(f'data-10K-BA-{year}.txt') as f:
        text[year] = f.read()
    tokens = re.findall('[a-z]+', text[year].lower())
    counts = Counter(t for t in tokens if t in lm_neg)
    rate[year] = {w: n / len(tokens) * 10000 for w, n in counts.items()}

# The words whose rate increased the most.
movers = sorted(rate[AFTER],
                key=lambda w: rate[AFTER][w] - rate[BEFORE].get(w, 0),
                reverse=True)[:10]
print(f'{"word":16}{BEFORE:>8}{AFTER:>8}   (per 10,000 words)')
for w in movers:
    print(f'{w:16}{rate[BEFORE].get(w, 0):8.1f}{rate[AFTER][w]:8.1f}')

# A word count is only a pointer; to understand it, read the word in
# context. Print a snippet around the first few occurrences of one
# of the top movers in the crisis-year filing. We take the runner-up,
# "adverse": the top mover, "loss", is routine accounting vocabulary
# that appears hundreds of times even in calm years, while "adverse"
# leads straight to the new risk-factor language.
word = movers[1]
print(f'\n"{word}" in the fiscal year {AFTER} filing:')
# The \b word boundaries match the exact word only, consistent with
# the token counts above ("adversely" is a separate dictionary word).
for m in list(re.finditer(r'\b' + word + r'\b',
                          text[AFTER], re.IGNORECASE))[:3]:
    snippet = text[AFTER][m.start() - 60:m.end() + 60]
    print('...', ' '.join(snippet.split()), '...')
