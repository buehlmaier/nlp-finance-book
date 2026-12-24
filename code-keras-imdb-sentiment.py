# Introduction to feedforward neural networks (FFNs) in NLP. Here we
# analyze the sentiment of movie reviews from the IMDb database.

from tensorflow import keras
from tensorflow.keras import layers

# Number of words to consider as features.
vocab_size = 10000
# Load the data, keeping only the top 10,000 (`vocab_size`) most
# frequent words.
(train_data, train_labels), (test_data, test_labels) = \
    keras.datasets.imdb.load_data(
        num_words=vocab_size)
# Inspect the first review.
print("First review (as word indices):", train_data[0])
print("First review label (0=negative, 1=positive):", train_labels[0])



# Get the word index file, mapping words to indices.
word_index = keras.datasets.imdb.get_word_index()
# Reverse the word index to obtain a mapping from indices to words.
reverse_word_index = {value: key for key, value in word_index.items()}
# Decode the first review. Unknown words are marked with `???` and we
# need to shift the index by `-3` to get the correct words.
print(' '.join([reverse_word_index.get(i - 3, '???')
                for i in train_data[0]]))



# Set the maximum review length.
maxlen = 500
# Pad sequences with zeros (post-padding) to ensure they all have the
# same length.
train_data = \
    keras.preprocessing.sequence.pad_sequences(
        train_data,
        value=0,
        padding='post',
        maxlen=maxlen)
test_data = \
    keras.preprocessing.sequence.pad_sequences(
        test_data,
        value=0,
        padding='post',
        maxlen=maxlen)
print("Shape of train data:", train_data.shape)
print("Shape of test data:", test_data.shape)




# Building the feedforward neural network (FFN): We build a simple FFN
# with an embedding layer, followed by flattening and two dense
# layers.
# 
# Embedding Layer: Transforms each word index into a dense vector of
# fixed size (32 in this case, but could also be a smaller number such
# as 16 for example). This layer learns word embeddings during
# training.
# 
# Global Average Pooling 1D layer: Reduces the sequence of embeddings
# into a single vector by averaging, effectively summarizing the
# information. Results in a shorter vector (compared to flattening),
# but may lose some information.
# 
# Dense layer with 16 units and ReLU activation introduces
# non-linearity.
# 
# Dropout layer with a dropout probability of 0.5. This means that
# during training, 50% of the neurons in the layer will be randomly
# set to zero (i.e. "dropped out") in each training iteration. This is
# an example of regularization. The primary purpose of dropout is to
# prevent overfitting, which occurs when a model learns noise from the
# training data rather than the underlying patterns. By randomly
# dropping neurons, the model is forced to learn more robust features
# that are less dependent on specific neurons.
# 
# Alternative A (commented out): Flatten layer: Flattens the 2D
# embeddings into a 1D vector to feed into the dense layers. Might
# result in a very long vector.
# 
# Alternative B (commented out): For better sequence modeling, switch
# to a recurrent layer (LSTM or GRU). This will capture long-range
# dependencies and typically yields good results on sequence data.
# 
# Alternative C (commented out): A small CNN with global max pooling
# can be quite effective for sentiment classification.
# 
# Output Dense layer with 1 unit and sigmoid activation outputs a
# probability between 0 and 1.
model = \
    keras.Sequential([
        layers.Embedding(input_dim=vocab_size, output_dim=32),
        # 
        layers.GlobalAveragePooling1D(),
        layers.Dense(16, activation='relu'),
        layers.Dropout(0.5),    # Optional: Reduce overfitting.
        # 
        # # Alternative A:
        # layers.Flatten()
        # layers.Dense(16, activation='relu'),
        # 
        # # Alternative B:
        # layers.LSTM(16),  # RNN LSTM.
        # 
        # # Alternative C:
        # layers.Conv1D(          # CNN.
        #     filters=32,
        #     kernel_size=3,
        #     activation='relu'),
        # layers.GlobalMaxPooling1D(),
        # 
        layers.Dense(1, activation='sigmoid')])
model.summary()
# We'll compile the model with the binary cross-entropy loss function
# and the Adam optimizer. We'll also track accuracy as a metric.
model.compile(
    optimizer='adam',
    loss='binary_crossentropy',
    metrics=['accuracy'])



# Before training, it's good practice to set aside a validation set to
# monitor the model's performance on unseen data during training. Here
# we are setting aside 10,000 samples for validation, and use the rest
# for training. (Note that you could alternatively use
# `train_test_split` from `sklearn` for splitting the data.)
x_val = train_data[:10000]      # For validation.
y_val = train_labels[:10000]
partial_x_train = train_data[10000:] # For training.
partial_y_train = train_labels[10000:]
# Train the model.
history = \
    model.fit(
        partial_x_train,
        partial_y_train,
        epochs=20,
        batch_size=256,
        validation_data=(x_val, y_val),
        verbose=1)
model.summary()



# Visualizing the training process can help in understanding the
# model's performance and detecting overfitting.
import matplotlib.pyplot as plt
history_dict = history.history
loss = history_dict['loss']
val_loss = history_dict['val_loss']
epochs = range(1, len(loss) + 1)
plt.plot(epochs, loss, 'bo', label='Training loss')  # 'bo' = blue dots.
plt.plot(epochs, val_loss, 'b', label='Validation loss')  # 'b' = solid blue line.
plt.title('Training and Validation Loss')
plt.xlabel('Epochs')
plt.ylabel('Loss')
plt.legend()
plt.show()



# After training, evaluate the model on the test dataset to see how
# well it generalizes.
results = model.evaluate(test_data, test_labels, verbose=2)
print("Test Loss:", results[0])      # Lower loss is better.
print("Test Accuracy:", results[1])  # Higher accuracy is better.



# Predict the probabilities for the test set.
predictions = model.predict(test_data)
# Since the model outputs probabilities, convert them to binary labels
# (0 or 1).
predicted_labels = (predictions > 0.5).astype(int).flatten()
# Compare predicted labels with actual labels.
for i in range(10):
    print(f'Review {i+1}:')
    print('Predicted Sentiment: ' + \
          ('Positive' if predicted_labels[i] == 1 else 'Negative'))
    print('Actual Sentiment: ' + \
          ('Positive' if test_labels[i] == 1 else 'Negative'))
    print('-' * 50)



from sklearn.metrics import confusion_matrix, classification_report
# Confusion Matrix: Shows the number of true positives, true
# negatives, false positives, and false negatives.
cm = \
    confusion_matrix(
        test_labels,
        predicted_labels)
print("Confusion Matrix:")
print(cm)
# Classification Report: Provides precision, recall, f1-score, and
# support for each class.
report = \
    classification_report(
        test_labels,
        predicted_labels,
        target_names=['Negative', 'Positive'])
print("\nClassification Report:")
print(report)



# You might want to predict sentiments for new reviews that are not
# part of the dataset. To do this, you need to preprocess the new text
# in the same way as the training data. Here's how:
from nltk.tokenize import word_tokenize
reviews = [
    "I absolutely loved this movie! The performances were "
    "outstanding and the plot was gripping.",
    "This was the worst film I have ever seen. Completely "
    "boring and a waste of time.",
    "An average movie with some good moments but overall not "
    "impressive."
]
for review in reviews:
    print(review)
    tokens = word_tokenize(review.lower()) # Better tokenizer.
    # `2` is typically the index for unknown words
    # (i.e. out-of-vocabulary word, OOV). And we need to shift the
    # index by `+3` to get the correct words, because the first few
    # indices are reserved for special tokens.
    sequence = \
        [word_index.get(word, 2 - 3) + 3 \
         for word in tokens]
    # Prepend <START> Token: Adds `1` at the beginning to signify the
    # start of the sequence.
    sequence = [1] + sequence
    processed_review = \
        keras.preprocessing.sequence.pad_sequences(
            [sequence],         # Must be a list of iterables.
            value=0,
            padding='post',
            maxlen=maxlen)
    prediction = model.predict(processed_review, verbose=0)[0][0]
    predicted_label = 'Positive' if prediction > 0.5 else 'Negative'
    print(f'Predicted Sentiment: {predicted_label} (Probability: {prediction:.4f})')
    print('-' * 80)
