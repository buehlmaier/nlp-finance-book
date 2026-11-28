from gensim.test.utils import common_texts
from gensim.models.doc2vec import Doc2Vec, TaggedDocument
common_texts  # Take a look at the common texts. Output is as follows:
# [['human', 'interface', 'computer'],
#  ['survey', 'user', 'computer', 'system', 'response', 'time'],
#  ['eps', 'user', 'interface', 'system'],
#  ['system', 'human', 'system', 'eps'],
#  ['user', 'response', 'time'],
#  ['trees'],
#  ['graph', 'trees'],
#  ['graph', 'minors', 'trees'],
#  ['graph', 'minors', 'survey']]
model = \
    Doc2Vec(
        [TaggedDocument(doc, [i]) \
            for i, doc in enumerate(common_texts)],
        vector_size=5,          # Dimensionality of feature vectors.
        window=2,     # Max distance between current & predicted word.
        min_count=1,  # Ignore words with lower frequency.
        workers=3)    # Number of worker threads to train the model.
# Show the vector for a new document.
model.infer_vector(['system', 'response'])
# Output is as follows. Note that the length of the output vector is
# as specified above in `vector_size`.
# array([-0.04900227,  0.00258817,  0.06024337,  0.0207104 , -0.01241806],
#       dtype=float32)
