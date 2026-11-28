# This file shows tokenization examples using the NLTK package.
from nltk.tokenize import \
    word_tokenize, sent_tokenize, regexp_tokenize, TweetTokenizer
word_tokenize("Hi there!")
sent_tokenize('Hello world. I love HK!')
# Make set of unique tokens.
set(word_tokenize('I love HK. I love NYC.'))
# Tokenize based on regular expression.
regexp_tokenize(
    'ACTOR #1: Have you found them?',
    r'\w+|#\d+|\?|!')
# Find hastags in tweets.
regexp_tokenize(
    'This is a great #NLP exercise.',
    r'#\w+')
# Find mentions and hashtags in tweets.
regexp_tokenize(
    'great #NLP exercise from @user123.',
    r'[#@]\w+')           # Alternative: r'#\w+|@\w+'
tt = TweetTokenizer()     # Instantiate the `TweetTokenizer` class.
[tt.tokenize(tweet) 
 for tweet in
 ['thanks @user123', '#NLP is fun!']]
