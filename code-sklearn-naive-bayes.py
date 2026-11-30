# This script illustrates how to use the naive Bayes classifier from
# the SciKit-Learn library.
import numpy as np
from sklearn.datasets import fetch_20newsgroups
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn import metrics     # To evaluate model performance.

# Load the 20 Newsgroups dataset with 3 categories for demo purposes.
categories = ['comp.graphics', 'sci.space', 'rec.sport.baseball']
data = \
    fetch_20newsgroups(
        subset='all',
        categories=categories, 
        remove=('headers', 'footers', 'quotes'))

X_text = data.data              # Raw text data.
y = data.target # Labels (0: comp.graphics, 1: rec.sport.baseball, 2: sci.space)

# Split up the data into training and testing. Split the RAW TEXTS
# first, so that the test documents cannot influence any modeling
# choices (such as which words enter the vocabulary below). Doing it
# the other way around would be a mild form of data leakage.
text_train, text_test, y_train, y_test = \
    train_test_split(
        X_text, # Each observation: One raw text document.
        y,      # Each observation: One dependent variable.
        test_size=0.20,         # 20% of dataset used for testing.
        random_state=42) # Seed for random shuffling of data for train & test.

# Convert text data into word counts (discrete, non-negative
# features). Here we limit ourselves to 100 features for simplicity.
# Fit the vectorizer on the training texts only; the test texts are
# merely transformed with the already-fitted vocabulary.
vectorizer = CountVectorizer(max_features=100)
count_train = vectorizer.fit_transform(text_train) # (n_samples, n_features)
count_test = vectorizer.transform(text_test)
# Instantiate the `MultinomialNB` class. Here "multinomial" refers to
# the features, i.e. you can have a multinomial distribution such as
# word counts (non-negative integers) as inputs to the model. If the
# result is suboptimal, you can change the `alpha` parameter.
nb = MultinomialNB()            # MultinomialNB(alpha=0.5)
# Determine internal parameters based on dataset. Pass the training
# count vectors first, and training labels second.
nb.fit(count_train, y_train)
# Get the class labels.
nb.classes_
# Log-probability of features occurring, given a class (in this case
# the first class, i.e. the class having 0-th index).
nb.feature_log_prob_[0]
# Make predictions of the label for test data.
pred = nb.predict(count_test)

# Test the accuracy of the predictions.
print(metrics.accuracy_score(y_test, pred))
# The confusion matrix shows correct and incorrect labels. On the
# output array, the MAIN DIAGONAL shows the true scores, i.e. the
# labels that have been CORRECTLY predicted. The TRUE LABELS
# correspond to the ROWS, while the PREDICTED LABELS correspond to the
# COLUMNS. For example, assuming you're looking at movie reviews, if
# you have in the second row corresponding to the label "sci-fi" and
# in the first column corresponding to the label "action", then the
# entry in the second row, first column shows you the number of movie
# reviews that are truly about sci-fi movies, but were incorrectly
# classified by the naive Bayes model as reviews of action movies.
print(metrics.confusion_matrix(
    y_test,                   # Actual labels.
    pred,                     # Labels predicted by naive Bayes model.
    labels=[0, 1, 2]))        # Reorder the resulting matrix.
# Precision, recall, and F1 score for each label. The "macro avg"
# row is the plain average over the three labels.
print(metrics.classification_report(
    y_test, pred, target_names=data.target_names))
