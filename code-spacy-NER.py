# This script shows how to do named entity recognition (NER) with
# spaCy. The example is taken from the spaCy documentation.
import spacy
nlp = spacy.load("en_core_web_sm")
doc = nlp('Apple is looking at buying U.K. startup for $1 billion')
doc.ents                        # Document attribute called `ents`.
# Investigate labels of first entity using `label_` attribute.
print(doc.ents[0], doc.ents[0].label_)
print(doc.ents[0].text, doc.ents[0].label_) # Same effect.
# Iterate over `doc.ents` and print out the text, start and end positions,
# and labels.
for ent in doc.ents:
    print(ent.text, ent.start_char, ent.end_char, ent.label_)
