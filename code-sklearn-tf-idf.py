# This code uses scikit-learn to calculate tf-idf. The code is very
# similar to the one used with `CountVectorizer` (which give BoW).
from sklearn.feature_extraction.text import TfidfVectorizer
# Here we instantiate the `TfidfVectorizer` class, which allows us to
# convert text documents to numeric vectors.
# 
# `max_df` tells sklearn to ignore terms that have a document
# frequency higher than this threshold when building the
# vocabulary.
# 
# `norm=None` avoids normalizing each document vector to a norm of
# one; it means we are not adjusting for document length (i.e. number
# of words in the document) in the example below. This is done for
# better illustration of how tf-idf is computed. For production, it is
# usually better to enable normalization, e.g. `norm='l2'`.
v = \
    TfidfVectorizer(
        stop_words='english',
        max_df=0.9,
        norm=None)
cp = [                          # Minimal corpus for illustration.
    'The sun filled the sky with a deep, deep red flame.',
    'The waves rolled along the shore in a graceful, gentle rhythm',
    'The winter sun touched the painting',
    'The painting was a field of flowers']
# Learn the vocabulary dictionary and return the document-term
# matrix. Tokenize and count word occurrences.
tfidf = v.fit_transform(cp)
# Each term found by the analyzer during the fit is assigned a unique
# integer index corresponding to a column in the resulting
# matrix. This interpretation of the columns can be retrieved as
# follows.
tfidf.toarray()                   # Print the document-term matrix.
tfidf.A                           # Using the `A` property.
v.get_feature_names_out()         # Which term is in which column?
# Inverse mapping from feature name to column index.
v.vocabulary_.get('painting')
# Mapping of documents to their tf-idf scores. Words that were not
# seen in the training corpus are ignored.
v.transform(['The dry painting.']).A
