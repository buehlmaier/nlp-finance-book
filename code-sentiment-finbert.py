# Score the chapter's six example sentences with FinBERT and compare
# the result with simple Loughran-McDonald word counts. FinBERT is a
# BERT model that was fine-tuned for financial sentiment on the
# Financial PhraseBank of Malo et al. (2014); the version used here
# is ProsusAI/finbert. Unlike a word count, the model reads the whole
# sentence, so it can take negation ("not profitable") and direction
# ("losses narrowed") into account. The output shows how far it gets.
# Run code-sentiment-LM-dictionary.py first.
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

# The Loughran-McDonald word lists for the comparison, read from the
# file that code-sentiment-LM-dictionary.py saves.
import re
LM = pd.read_csv('data-LM-master-dictionary.csv')
lm_neg = set(LM.loc[LM['Negative'] > 0, 'Word'].str.lower())
lm_pos = set(LM.loc[LM['Positive'] > 0, 'Word'].str.lower())

# The pipeline downloads the model (about 420 MB) on first use. For
# each sentence it returns one label (positive, negative, or neutral)
# and the probability the model assigns to that label.
finbert = pipeline('text-classification', model='ProsusAI/finbert')

# In the output, "L-M: 0+/1-" means that the sentence contains no
# positive and one negative Loughran-McDonald word.
for s in sentences:
    tokens = re.findall('[a-z]+', s.lower())
    n_pos = sum(t in lm_pos for t in tokens)
    n_neg = sum(t in lm_neg for t in tokens)
    r = finbert(s)[0]
    print(f'{s:46} L-M: {n_pos}+/{n_neg}-   '
          f"FinBERT: {r['label']} ({r['score']:.2f})")

# Two warnings for reading this output. First, the probability says
# how sure the model is of its label. It does not say how much the
# news matters: a confident 'negative' for a routine detail is not
# worse news than a hesitant 'negative' for a sentence that doubts
# whether the firm can survive. Second, 'neutral' is one of the three
# labels the model was trained to give. Do not read it as a sign that
# the sentence expresses uncertainty, that it mixes good and bad
# news, or that the dictionary found no word in it.

# FinBERT can only read short inputs, at most 512 tokens at a time.
# To score a 10-K you would split it into sentences, classify each
# one, and summarize the labels, for example as the share of
# sentences labeled negative. Do not let the software cut the filing
# off after its first 512 tokens: you would then score only its
# beginning.
