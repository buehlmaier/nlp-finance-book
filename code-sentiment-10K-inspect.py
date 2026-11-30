# When the monitoring table flags a year, the next step is to look
# inside the filings: which words drove the jump in the negative
# share, and in what context do they appear? Here we compare Boeing's
# calm fiscal year 2018 with the crisis year 2020, and add fiscal
# year 2024 to see which of these words have receded since. Run
# code-sentiment-LM-dictionary.py and code-sentiment-10K-download.py
# first.
import re
import pandas as pd
from collections import Counter

LM = pd.read_csv('data-LM-master-dictionary.csv')
lm_neg = set(LM.loc[LM['Negative'] > 0, 'Word'].str.lower())

BEFORE, AFTER, LATER = 2018, 2020, 2024

# Count each negative word's occurrences per 10,000 words, so the
# filings are comparable despite their different lengths.
rate = {}
text = {}
for year in (BEFORE, AFTER, LATER):
    # The files are stored as UTF-8. We say so explicitly, as Python
    # on Windows may assume another encoding.
    with open(f'data-10K-BA-{year}.txt', encoding='utf-8') as f:
        text[year] = f.read()
    tokens = re.findall('[a-z]+', text[year].lower())
    counts = Counter(t for t in tokens if t in lm_neg)
    rate[year] = {w: n / len(tokens) * 10000 for w, n in counts.items()}

# The words whose rate increased the most between the calm and the
# crisis year, together with their rate in the later year.
movers = sorted(rate[AFTER],
                key=lambda w: rate[AFTER][w] - rate[BEFORE].get(w, 0),
                reverse=True)[:15]
print(f'{"word":16}{BEFORE:>8}{AFTER:>8}{LATER:>8}'
      '   (per 10,000 words)')
for w in movers:
    print(f'{w:16}{rate[BEFORE].get(w, 0):8.1f}{rate[AFTER][w]:8.1f}'
          f'{rate[LATER].get(w, 0):8.1f}')

# A count cannot tell us what a word refers to. For that, read the
# word where it appears in the filing. Print a snippet around the
# first three occurrences of one of the top movers in the crisis-year
# filing. We take the second word, "adverse": the first, "loss", is
# ordinary accounting vocabulary that is frequent even in a calm year
# (see its 2018 rate above), while "adverse" leads to warnings about
# risks.
word = movers[1]
print(f'\n"{word}" in the fiscal year {AFTER} filing:')
# The \b word boundaries match the exact word only, consistent with
# the token counts above ("adversely" is a separate dictionary word).
for m in list(re.finditer(r'\b' + word + r'\b',
                          text[AFTER], re.IGNORECASE))[:3]:
    snippet = text[AFTER][m.start() - 60:m.end() + 60]
    print('...', ' '.join(snippet.split()), '...')
