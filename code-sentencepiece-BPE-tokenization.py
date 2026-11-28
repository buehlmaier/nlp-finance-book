# This script uses the SentencePiece library to demonstrate byte pair
# encoding (BPE).
import sentencepiece as spm

# Train a BPE model. In real-world applications, the vocabulary size
# (`vocab_size` parameter) is usually between 10,000 and
# 30,000. However, in the "small" example we just choose 50 for
# demonstration purposes.
spm.SentencePieceTrainer.train(
    input='data-example-text-document.txt',
    model_prefix='data-bpe-model',
    vocab_size=50,              # Adjust vocabulary size as needed.
    model_type='bpe')           # Use BPE (Byte Pair Encoding).

# Load the trained model.
sp = spm.SentencePieceProcessor(model_file='data-bpe-model.model')

# Tokenize a sentence.
sentence = 'Gardening brings peace and joy, connecting people with nature.'
# Note that during real-world applications, you could use
# `out_type=int` which produces output tokens that are integer indices
# instead of strings.
tokens = sp.encode(sentence, out_type=str)
# Take a look at the BPE tokens of the example sentence. Note that `_`
# is a special character used by spm to indicate a word boundary.
print(tokens)

# Decode the tokens back to a sentence.
print(sp.decode(tokens))

# Clean up files generated during model training.
import os
os.remove('data-bpe-model.model')
os.remove('data-bpe-model.vocab')
