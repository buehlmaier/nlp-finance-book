# Score the running example sentences with FinBERT, a BERT model
# fine-tuned for financial sentiment (checkpoint ProsusAI/finbert,
# trained on the Financial PhraseBank of Malo et al., 2014), and
# compare the labels with simple Loughran-McDonald word counts. A
# contextual model reads whole sentences, so it can handle negation
# and direction, which no word-counting method can.
import pandas as pd
from transformers import pipeline

sentences = [
    'Losses narrowed substantially.',
    'The company is not profitable.',
    'Revenue increased, but margins deteriorated.',
    'Oil prices rose sharply.',
    'Management expects margins to recover.',
    'Growth slowed from 12% to 3%.',
]

# Loughran-McDonald word counts per sentence, for comparison (see
# code-sentiment-LM-dictionary.py).
import re
LM = pd.read_csv('data-LM-master-dictionary.csv')
lm_neg = set(LM.loc[LM['Negative'] > 0, 'Word'].str.lower())
lm_pos = set(LM.loc[LM['Positive'] > 0, 'Word'].str.lower())

# The pipeline downloads the model (about 420 MB) on first use. It
# returns one label per sentence - positive, negative, or neutral -
# together with the model's probability for that label.
finbert = pipeline('text-classification', model='ProsusAI/finbert')

for s in sentences:
    tokens = re.findall('[a-z]+', s.lower())
    n_pos = sum(t in lm_pos for t in tokens)
    n_neg = sum(t in lm_neg for t in tokens)
    r = finbert(s)[0]
    print(f'{s:46} L-M: {n_pos}+/{n_neg}-   '
          f"FinBERT: {r['label']} ({r['score']:.2f})")

# Two warnings for interpreting such output. First, the probability
# is the model's confidence in its label, not the size of the
# financial impact: a confident 'negative' about a routine detail is
# not worse news than a hesitant 'negative' about going concern.
# Second, 'neutral' is a label of its own, not the same thing as
# uncertainty, mixed sentiment, or a sentence the dictionaries simply
# do not match.

# FinBERT accepts only short inputs (512 tokens). To score a 10-K you
# would split it into sentences, classify each, and aggregate, e.g.
# the share of negative sentences. Never silently truncate the
# document to its first 512 tokens.
