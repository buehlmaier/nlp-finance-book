# Part-of-speech (POS) tagging, noun phrase extraction, and dependency
# parsing using the spaCy library.
import spacy
# Load the pre-trained language model.
nlp = spacy.load('en_core_web_sm')
# Process the text.
text = "The quick brown fox jumps over the lazy dog."
doc = nlp(text)             # Get a `Doc` object via the `nlp` object.
# POS tagging.
print("POS tagging:")
for token in doc:
    print(f"{token.text:10} {token.pos_:10}")
# Noun phrase extraction (noun chunks).
print("\nNoun phrases:")
for chunk in doc.noun_chunks:
    print(chunk.text)
# Dependency parsing.
print("\nDependency parsing:")
for token in doc:
    print(f"{token.text:10} {token.dep_:10} {token.head.text:10}")
