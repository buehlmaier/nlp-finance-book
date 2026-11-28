# Part-of-speech tagging and noun phrase parsing using NLTK.
from nltk import pos_tag, RegexpParser, DependencyGraph, word_tokenize
# Input sentence.
sentence = 'The quick brown fox jumps over the lazy dog.'
# Tokenize the sentence.
tokens = word_tokenize(sentence)
# Part-of-speech tagging.
pos_tags = pos_tag(tokens)
print('Part-of-speech tags:')
print(pos_tags)
# Define a noun phrase chunk grammar. Here we define a noun phrase as
# an optional determiner (such as "the," "a," or "an"), followed by
# zero or more adjectives, and ending with a singular noun. More
# complex rules can be created to capture different types of noun
# phrases or other syntactic structures.
grammar = 'NP: {<DT>?<JJ>*<NN>}'
# Create a RegexpParser object.
chunk_parser = RegexpParser(grammar)
# Parse the sentence using the chunk grammar.
chunk_tree = chunk_parser.parse(pos_tags)
print('\nNoun phrases:')
chunk_tree.pretty_print()
