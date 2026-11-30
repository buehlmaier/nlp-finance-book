# Score the chapter's six example sentences with the two generic
# tools from earlier in the chapter, AFINN and VADER, and list the
# words that the Loughran-McDonald dictionary matches in each of
# them. Short sentences make the limits of word counting easy to see.
# Run code-sentiment-LM-dictionary.py first.
import re
import nltk
import pandas as pd
from afinn import Afinn
from nltk.sentiment.vader import SentimentIntensityAnalyzer

sentences = [
    'Losses narrowed substantially.',
    'The company is not profitable.',
    'Revenue increased, but margins deteriorated.',
    'Oil prices rose sharply.',
    'Management expects margins to recover.',
    'Growth slowed from 12% to 3%.',
]

# VADER needs its word list, which NLTK downloads on first use.
nltk.download('vader_lexicon', quiet=True)
afinn = Afinn()
vader = SentimentIntensityAnalyzer()

# Loughran-McDonald word lists, as saved by
# code-sentiment-LM-dictionary.py.
LM = pd.read_csv('data-LM-master-dictionary.csv')
lm_neg = set(LM.loc[LM['Negative'] > 0, 'Word'].str.lower())
lm_pos = set(LM.loc[LM['Positive'] > 0, 'Word'].str.lower())

# AFINN returns the sum of its word scores (each between -5 and +5).
# VADER returns several scores; 'compound' is its overall score
# between -1 and +1. For Loughran-McDonald we print the matched words
# themselves rather than a score.
for s in sentences:
    tokens = re.findall('[a-z]+', s.lower())
    pos = [t for t in tokens if t in lm_pos]
    neg = [t for t in tokens if t in lm_neg]
    print(f'{s:46}AFINN: {afinn.score(s):+.0f}   '
          f"VADER: {vader.polarity_scores(s)['compound']:+.2f}   "
          f'L-M positive: {pos}, negative: {neg}')
