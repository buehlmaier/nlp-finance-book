# This code uses scikit-learn to calculate bag-of-words
# (BOW). `CountVectorizer` implements both tokenization and occurrence
# counting in a single class.
from sklearn.feature_extraction.text import CountVectorizer
# Instantiate a class that converts text documents to numeric vectors.
v = CountVectorizer(stop_words='english')
# Minimal corpus for illustration.
cp = [ 
    'The sun filled the sky with a deep, deep red flame.',
    'The waves rolled along the shore in a graceful, gentle rhythm',
    'The winter sun touched the painting',
    'The painting was a field of flowers']
# Learn the vocabulary dictionary and return the document-term
# matrix. Tokenize and count word occurrences.
bow = v.fit_transform(cp)
# Each term found by the analyzer during the fit is assigned a unique
# integer index corresponding to a column in the resulting
# matrix. This interpretation of the columns can be retrieved as
# follows.
bow.toarray()                   # Print the document-term matrix.
bow.A                           # Using the `A` property.
v.get_feature_names_out()       # Which term is in which column?
# Inverse mapping from feature name to column index.
v.vocabulary_.get('painting')
# Mapping of documents to BOW. Words that were not seen in the
# training corpus are ignored.
v.transform(['The dry painting.']).toarray()
