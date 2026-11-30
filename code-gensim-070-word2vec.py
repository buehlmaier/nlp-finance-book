# This script contains a basic example on how to use word2vec in
# gensim. It first trains its own word vectors on the ten Boeing
# annual reports (10-K filings) from the sentiment chapter. Then it
# loads ready-made word vectors that were trained on far more text.

# Import modules and set up logging. Gensim then reports what it is
# doing, in lines that start with the date and time.
import glob, logging, re
import gensim.downloader as api
from gensim.models import KeyedVectors, Word2Vec
from gensim.utils import simple_preprocess
logging.basicConfig(
    format='%(asctime)s : %(levelname)s : %(message)s',
    level=logging.INFO)

# word2vec expects a sequence of sentences as its input. In this
# example, each sentence is a list of words. This is fine, but
# everything is in RAM so if you have lots of sentences this could
# be a problem. Iterables to the rescue! In fact, all gensim
# requires is to get the sentences sequentially, e.g. using an
# iterable (see further below).
sentences = [['1st', 'sentence'], ['2nd', 'sentence']]
# Train word2vec on the two sentences. By default, words that occur
# fewer than five times are ignored, so we lower that threshold
# here.
model = Word2Vec(sentences, min_count=1)
# Show the words the model knows. The output is
# ['sentence', '2nd', '1st'].
print(model.wv.index_to_key)

# Here the input is in several files on disk, the Boeing 10-K
# filings. Using an iterable, only one file has to be in RAM at a
# time. The iterable reads one file, splits its text into sentences
# and yields one sentence after another, each as a list of words.
class MySentences:            # This class instantiates an iterable.
    def __init__(self, pattern): # Constructor method.
        self.pattern = pattern

    def __iter__(self):       # Here we define a generator function.
        for fname in sorted(glob.glob(self.pattern)):
            # The files are stored as UTF-8. We say so explicitly,
            # as Python on Windows may assume another encoding.
            with open(fname, encoding='utf-8') as f:
                text = f.read()
            # A sentence ends at a period followed by white space.
            for sentence in re.split(r'(?<=\.)\s', text):
                # Lowercase the sentence, drop numbers and
                # punctuation, keep words of 2 to 15 letters.
                yield simple_preprocess(sentence)

# Here we get a memory-friendly iterable and hand it over to
# gensim's word2vec. Gensim will run several passes over the
# iterable. The first one is to collect words and frequencies to
# build an internal dictionary structure. The later ones are to
# train the neural model.
sentences = MySentences('data-10K-BA-*.txt') # Create the iterable.
model = Word2Vec(sentences)

# If your input stream is non-repeatable (it can be read only once),
# you can perform the steps mentioned above manually. Here `iter()`
# turns our iterable into such a 1-pass stream. Each of the two
# steps uses up one stream, and training is limited to one pass.
model = Word2Vec(epochs=1)      # Empty model, no training yet.
model.build_vocab(iter(sentences)) # Collect words and frequencies.
model.train(
    iter(sentences),            # A fresh 1-pass stream.
    total_examples=model.corpus_count, # Sentences found above.
    epochs=model.epochs)

# If you want to fine-tune the training, you can change some
# parameters. (Code written for gensim 3 uses the older names `size`
# and `iter` for `vector_size` and `epochs`.)
model = \
    Word2Vec(
        sentences,
        min_count=10,     # Prune infrequent words. Default is 5.
        vector_size=200,  # Length of word vectors. Default is 100.
        workers=4)        # Threads for training. Default is 3.

# Which words does the model place closest to a given word? Each
# result comes with its cosine similarity to that word. One run gave
# 'airplane', 'airplanes', 'jet', 'spare', 'assembly' for the first
# line and 'grounding', 'considerations', 'accidents', 'resumption',
# 'deliveries' for the second one (the 737 MAX airplane). Your
# output will differ a little from run to run, as the training
# threads do not handle the sentences in exactly the same order
# every time. Set `workers=1` if you need the same output in every
# run.
print(model.wv.most_similar('aircraft', topn=5))
print(model.wv.most_similar('max', topn=5))

# You can save and load the model to/from file.
model.save('data-gensim-word2vec.model')
new_model = Word2Vec.load('data-gensim-word2vec.model')
# You can continue to train it with more sentences. Words the model
# has not seen before (here 'tomorrow') are ignored. To add such
# words, first call `new_model.build_vocab(more_sentences,
# update=True)`. A new word is still left out if it occurs fewer
# than `min_count` times in the new sentences. Gensim warns that the
# learning rate `alpha` is higher than before: the first training
# lowered it step by step, and now it starts from the top again.
more_sentences = [['boeing', 'delivered', 'aircraft', 'tomorrow'],
                  ['airlines', 'order', 'more', 'aircraft']]
new_model.train(
    more_sentences,
    total_examples=len(more_sentences),
    epochs=new_model.epochs)

# Originally, word2vec was released by Google and was written in
# C. You can write and read the format used by that implementation
# as well. Such a file holds only the word vectors, not the neural
# model, so what you load can be queried but not trained further.
model.wv.save_word2vec_format(
    'data-gensim-word2vec-vectors.txt', binary=False)
wv = KeyedVectors.load_word2vec_format(
    'data-gensim-word2vec-vectors.txt', binary=False)
# Using gzipped/bz2 files works too, no need to unzip.
model.wv.save_word2vec_format(
    'data-gensim-word2vec-vectors.bin.gz', binary=True)
wv = KeyedVectors.load_word2vec_format(
    'data-gensim-word2vec-vectors.bin.gz', binary=True)

# Ten annual reports of one company are far too little text for
# questions about everyday language. For example, the model has no
# vector for the word 'king'. Output: False.
print('king' in wv)

# So we now load ready-made word vectors: 400,000 words with 50
# numbers each, trained on Wikipedia and newswire text. They come
# from GloVe, an alternative to word2vec, but are used in the same
# way. The first call downloads them (about 66 MB) into the folder
# `gensim-data` in your home folder. See
# https://github.com/RaRe-Technologies/gensim-data for details.
wv = api.load('glove-wiki-gigaword-50')

# You can find the most similar words. Here we ask which word is to
# 'king' what 'woman' is to 'man'. The output is
# [('queen', 0.8523604273796082)].
print(wv.most_similar(
    positive=['woman', 'king'],
    negative=['man'],
    topn=1))
# You can check which word does not match. Here the output is
# 'cereal'.
print(wv.doesnt_match(['breakfast', 'cereal', 'dinner', 'lunch']))
# You can also check the similarity between different words. Here
# the output is 0.8860338.
print(wv.similarity('woman', 'man'))

# If you need the raw output vectors.
print(wv['computer'])           # Raw NumPy vector of a word.
# If you want them en-masse as a two-dimensional NumPy matrix. Here
# we only print its size, which is (400000, 50).
print(wv.vectors.shape)
