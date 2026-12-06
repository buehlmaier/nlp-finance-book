# Companion code repository

Code and data accompanying *Text Analytics and Natural Language
Processing in Finance: A Practical Guide with Python* by Matthias
Buehlmaier (HKU Business School, The University of Hong Kong).

The scripts here are the complete versions of the code that the book
prints or excerpts.

## How to run the code

- Run the scripts **from inside this folder**, in the order the book
  presents them. Some scripts read files that an earlier script in the
  same chapter saves (for example, the scripts of the sentiment
  chapter build on `code-sentiment-LM-dictionary.py` and
  `code-sentiment-10K-download.py`).
- Every file a script downloads or creates has a name starting with
  `data-`. Most of these files are not part of the repository,
  because the scripts recreate them. The exceptions are the Boeing
  files listed below. They are committed so that you can skip the
  downloads from SEC EDGAR and Yahoo Finance and still reproduce the
  numbers printed in the book. If you do run
  `code-sentiment-10K-download.py`, it replaces the Boeing 10-K files
  and their index with a fresh download. The sentiment chapter also
  needs the Loughran–McDonald dictionary, which is not part of the
  repository (see the notes below).
- Pretrained models that a library fetches by itself are not saved in
  this folder. The library keeps them in a folder of its own and
  reuses them on later runs: gensim stores its word vectors in the
  folder `gensim-data` in your home folder, and Hugging Face models go
  into the Hugging Face cache folder.
- Install the Python packages as they are introduced in the book
  (pandas, NLTK, gensim, scikit-learn, and so on), or install
  everything at once with

  ```
  pip install -r requirements.txt
  ```

  `requirements.txt` pins the versions the scripts were verified
  with (under Python 3.13); newer versions will usually work too.
  Run this command in a virtual environment or in a separate conda
  environment, not in Anaconda's `base` environment, where it would
  replace packages that conda manages. The book's appendix "Python
  Installation" shows both ways. On a Mac with an Intel processor
  the command stops with an error, because TensorFlow and PyTorch
  are not published for these Macs in the pinned versions.
- Two packages need models or data that you download once, in
  addition to installing the package. For spaCy:

  ```
  python -m spacy download en_core_web_sm
  ```

  For NLTK, in Python:

  ```
  import nltk
  nltk.download('book')
  nltk.download('punkt_tab')
  nltk.download('averaged_perceptron_tagger_eng')
  nltk.download('maxent_ne_chunker_tab')
  ```

## Data files included in the repository

| File | Description |
| --- | --- |
| `data-example-text-document.txt` | Short example document used in the tokenization section of the chapter "Text Preprocessing" |
| `data-gensim-mycorpus.txt` | Tiny example corpus (one document per line) used in the gensim streaming-corpus section |
| `data-stock-market-extract.csv` | Daily stock market data for a few large technology stocks (from Yahoo Finance), used in the appendix "Data Munging with Pandas" |
| `data-accounting-extract.csv` | Quarterly accounting data for the same companies (from their SEC filings), used in the same appendix |
| `data-10K-BA-<year>.txt` | Boeing 10-K filings (fiscal years 2016-2025), text extracted from SEC EDGAR; a frozen snapshot of the sample behind the numbers printed in the sentiment chapter, so you can skip `code-sentiment-10K-download.py`; the word2vec example trains on them too |
| `data-10K-BA-index.csv` | Filing dates and accession numbers for those 10-Ks, read by the returns script |
| `data-prices-BA-SP500.csv` | Daily closing prices of Boeing and the S&P 500 (from Yahoo Finance), saved by `code-sentiment-returns.py`; frozen so the return numbers reproduce even if the data source revises its prices |

## Notes

- **Loughran–McDonald dictionary:** `code-sentiment-LM-dictionary.py`
  downloads the Master Dictionary from its official distribution link.
  If the download fails with a "quota exceeded" error, try again later
  or download the CSV manually from
  <https://sraf.nd.edu/loughranmcdonald-master-dictionary/> and save it
  in this folder as `data-LM-master-dictionary.csv`; the other
  sentiment scripts read this saved copy. The dictionary is free for
  academic research; see the SRAF page for its terms of use.
- **Wikipedia corpus:** `code-gensim-050-LSA.py` and
  `code-gensim-060-LDA.py` read a corpus built from the English
  Wikipedia, which is not part of the repository. They expect the
  files `wiki_en_wordids.txt.bz2` and `wiki_en_tfidf.mm` in a folder
  `data-wiki-en` *one level above* this folder. You build them
  yourself, and the first piece of the Wikipedia dump is enough
  (about 300 MB in late 2026, a few minutes to convert). On
  <https://dumps.wikimedia.org/enwiki/latest/>, download the file
  whose name starts with `enwiki-latest-pages-articles1.xml-p`.
  Create the folder `data-wiki-en`, then run this command in the
  folder with the scripts, with the name of your file in place of
  `FILE`:

  ```
  python -m gensim.scripts.make_wiki FILE ../data-wiki-en/wiki_en
  ```

  The book's chapter "Data Sources" has the details.
- **API keys:** the scripts for NewsData.io and OpenRouter read your
  personal API key from a file *one level above* this folder (for
  example, `../code-API-key-newsdataio.txt`), so keys can never end up
  in the repository by accident. You create these files yourself: the
  comments at the top of the two scripts say what goes into them. The
  Alpha Vantage script runs with the key `demo` written in the script
  (`mykey = 'demo'`), which only works for its first part. Replace
  `demo` with your own key, or put the key into
  `../code-API-key-alphavantage.txt` and uncomment the two lines that
  read it, near the top of the script.
- **Local language model:** `code-API-Ollama.py` talks to a program on
  your own computer, not to a website. Install Ollama from
  <https://ollama.com/>, keep it running, and download the model once
  with `ollama pull llama3.2` (about 2 GB).
