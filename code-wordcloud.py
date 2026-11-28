# This script shows how to generate a word cloud (also known as tag
# cloud).
from wordcloud import WordCloud, STOPWORDS
import matplotlib.pyplot as plt

# Prepare the text data with repeated words.
text = '''Python Python wordcloud wordcloud example code 
programming AI assistant tutorial library text data visualization 
data data data visualization visualization visualization AI AI AI 
assistant assistant'''

# Set up the word cloud configuration. Words that show up more often
# will appear larger in the word cloud.
wc = \
    WordCloud(
        width=800,
        height=800,
        background_color='white',
        stopwords=STOPWORDS,  # Remove stop words.
        min_font_size=10).\
    generate(text)
# Using `words_` attribute to take a look at the words and their
# frequencies.
wc.words_ 
# Display the word cloud using matplotlib.
plt.figure(figsize=(8, 8), facecolor=None)
plt.imshow(
    wc,              # Matplotlib calls `wc.__array__()` for plotting.
    interpolation='bilinear')
plt.axis('off')
plt.tight_layout(pad=0)
plt.show()
