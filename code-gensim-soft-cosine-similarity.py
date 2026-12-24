from nltk.corpus import stopwords
from gensim.corpora import Dictionary
from gensim.models import TfidfModel
import gensim.downloader as api
from gensim.similarities import \
    SparseTermSimilarityMatrix, WordEmbeddingSimilarityIndex

# Define a text corpus containing example data. Here each element is a
# separate text document. In this specific example, each text document
# has only one sentence, although the code also works for documents
# containing several sentences.
#
# The text documents are specifically chosen to NOT have any words in
# common. So a cosine similarity measure would have problems detecting
# meaningful similarity. In contrast, the soft cosine measure (SCM)
# will still be able to pick up whether or not two documents are
# indeed similar. Specifically, the first and second document should
# be similar according to SCM, although they do not share the same
# words.
cp = ['Obama speaks to the media in Illinois',
      'The President greets the press in Chicago',
      'Oranges are a tasty fruit']

def preprocess(doc):      # Tokenize a document and remove stop words.
    return [w for w in doc.lower().split() \
            if w not in stopwords.words('english')]

cp = [preprocess(doc) for doc in cp]

# Compute bag-of-words (BoW).
d = Dictionary(cp)
cp = [d.doc2bow(doc) for doc in cp]

# Compute tf-idf.
tfidf = TfidfModel(cp)
cp = [tfidf[doc] for doc in cp]

# Load GloVe vectors. These are "word embeddings," i.e. representation
# of words by real-valued vectors. The GloVe model will be stored in
# the folder `gensim-data` in your home folder. Here we use the
# `glove-twitter-25` model for demonstration purposes because it is
# relatively small (around 100MB). For production you could load a
# larger model if you like. See
# https://github.com/RaRe-Technologies/gensim-data for details.
model = api.load('glove-twitter-25')
# Compute the sparse term similarity matrix.
termsim_matrix = \
    SparseTermSimilarityMatrix(
        # Cosine similarities between word embeddings.
        WordEmbeddingSimilarityIndex(model),
        d,                                   # Dictionary from BoW.
        tfidf)                               # tf-idf model.
# Define a function to compute the soft cosine measure (SCM).
def SCM(docA, docB):
    return termsim_matrix.inner_product(docA, docB, normalized=(True, True))

# Compute the SCM for several document pairs.
SCM(cp[0], cp[1]) # Should be similar, even though no words in common.
SCM(cp[0], cp[2]) # Should be dissimilar.
