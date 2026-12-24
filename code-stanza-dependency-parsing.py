# Dependency parsing using Stanza, which provides a neural
# network-based dependency parser.
import stanza
# Initialize the Stanza pipeline. By specifying `processors=` you can
# control which NLP tasks are performed by the pipeline.
nlp = stanza.Pipeline(lang='en', processors='tokenize,mwt,pos,lemma,depparse')
# Process the input sentence.
doc = nlp('The quick brown fox jumps over the lazy dog.')
# Extract and print dependency relations.
for sent in doc.sentences:
    for dep in sent.dependencies:
        head = dep[0]
        relation = dep[1]
        dependent = dep[2]
        print(f'{dependent.text} ({head.id}-{dependent.id})'
              f' -> {relation} ({head.text}-{relation})')
