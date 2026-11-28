# Part-of-speech tagging and noun phrase extraxtion using
# TextBlob. TextBlob doesn't provide direct dependency parsing.
from textblob import TextBlob
text = "The quick brown fox jumps over the lazy dog."
# Create a TextBlob object.
blob = TextBlob(text)
# Part-of-speech (POS) tagging.
print("Part-of-speech tagging:")
print(blob.tags, '\n')
# Noun phrase extraction.
print("Noun phrases:")
print(blob.noun_phrases, '\n')
