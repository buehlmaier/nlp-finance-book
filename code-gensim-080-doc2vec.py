# This script illustrates doc2vec in gensim. It uses nine very short
# example documents that come with gensim.
from gensim.test.utils import common_texts
from gensim.models.doc2vec import Doc2Vec, TaggedDocument
print(common_texts) # Take a look at the documents. Output:
# [['human', 'interface', 'computer'],
#  ['survey', 'user', 'computer', 'system', 'response', 'time'],
#  ['eps', 'user', 'interface', 'system'],
#  ['system', 'human', 'system', 'eps'],
#  ['user', 'response', 'time'],
#  ['trees'],
#  ['graph', 'trees'],
#  ['graph', 'minors', 'trees'],
#  ['graph', 'minors', 'survey']]
# Documents 0 to 4 are about people using computers, documents 5 to
# 8 are about graphs.

# The input to Doc2Vec is a sequence of `TaggedDocument` objects.
# Each such object holds two lists, the words of one document and
# its tags. A tag is only a name for the document, not a class label
# such as 'positive'. Here every document gets one tag, its number.
# This is the usual case, although a document may carry several
# tags. WHY DO WE NEED TAGS? Because doc2vec learns one vector per
# tag, in the same way as word2vec learns one vector per word. The
# vector of a tag is the vector of its document.
documents = [TaggedDocument(doc, [i])
             for i, doc in enumerate(common_texts)]
print(documents[0])
# Output: TaggedDocument<['human', 'interface', 'computer'], [0]>
# For a large corpus you can hand over an iterable instead of a
# list. It reads the documents from disk and yields one
# `TaggedDocument` at a time, like the iterable for sentences in
# `code-gensim-070-word2vec.py`.

# Train the model. Nine short documents are very little text, so we
# let the model pass over them 1,000 times (the default is 10).
model = \
    Doc2Vec(
        documents,
        vector_size=20, # Length of each document vector.
        window=2,     # Max distance from current to predicted word.
        min_count=1,  # Ignore words with lower frequency.
        workers=3,    # Number of worker threads to train the model.
        epochs=1000)  # Number of passes over the documents.

# Show the vector of a training document, here document 0. Its
# length is as specified above in `vector_size`. (The model also
# learns word vectors, which are under `model.wv` as in word2vec.)
print(model.dv[0])
# Show the training documents most similar to document 0, each with
# its cosine similarity. Our run gave documents 1, 4, 2 and 3 first
# (similarities 0.94 to 0.91), then 5, 8, 6 and 7 (0.88 to 0.75). So
# the documents on the same topic as document 0 come first, although
# the gap to the documents about graphs is small.
print(model.dv.most_similar(0, topn=8))

# Compute the vector for a new document that was not used in
# training. This leaves the model as it is: the new document is not
# added to it. The numbers of the vector differ a little every time
# you run the script, because gensim starts from a random vector
# that changes with every start of Python.
vector = model.infer_vector(['system', 'response'])
print(vector)
# Show the training documents most similar to the new document. Our
# runs gave documents 4, 1 and 2 (similarities 0.96 to 0.99). Each
# of them shares a word with the new document.
print(model.dv.most_similar([vector], topn=3))

# You can save and load Doc2Vec models the usual way.
model.save('data-gensim-doc2vec.model')
model_loaded = Doc2Vec.load('data-gensim-doc2vec.model')
