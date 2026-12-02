# This script uses a BERT model from the Hugging Face `transformers`
# library to analyze movie reviews from the IMDb dataset.

import numpy as np
import evaluate
from transformers import (
    AutoTokenizer, 
    AutoModelForSequenceClassification, 
    TrainingArguments, 
    Trainer)
from datasets import load_dataset

# Use a pretrained BERT model. Here we use 'distilbert-base-uncased'
# which is a smaller model than 'bert-base-uncased'.
bert_model = 'distilbert-base-uncased'

# Load the IMDb dataset.
dataset = load_dataset('stanfordnlp/imdb')
# Select a few samples for training and testing. This is done purely
# to speed up model training for demonstration. For production, you
# would skip this step and use the whole dataset. We shuffle first
# because each split is sorted by label: its first 12,500 reviews
# are all negative, so the first few samples would all have the
# same label.
dataset['train'] = \
    dataset['train'].shuffle(seed=42).select(range(1000))
dataset['test'] = \
    dataset['test'].shuffle(seed=42).select(range(200))

# Instantiate the tokenizer from `transformers` using the vocabulary
# of a pretrained BERT model. 
tokenizer = AutoTokenizer.from_pretrained(bert_model)
# Tokenization function. This is just a wrapper around the `tokenizer`
# with a few parameter values set. For the number of tokens that can
# be generated from the text, `max_length`, we use a very small value
# so that model training will not take too long. For production you
# would use something like `max_length=256`.
def tokenize_function(example):
    return \
        tokenizer(
            example['text'],
            padding='max_length',
            truncation=True,
            max_length=32)
# Apply tokenization on `dataset` by applying the tokenization
# function to each element of `dataset`.
tokenized_datasets = \
    dataset.\
    map(
        tokenize_function,
        batched=True)

# Set the format of the datasets for PyTorch. We use PyTorch because
# it is tightly integrated with the `transformers` library.
tokenized_datasets = \
    tokenized_datasets.\
    rename_column(
        'label',
        'labels')   # Necessary for compatibility with `Trainer`.
tokenized_datasets.\
    set_format(
        'torch',
        columns=['input_ids', 'attention_mask', 'labels'])

# Instantiate the pre-trained BERT model for sequence
# classification. There will be a message that some weights were not
# initialized. We will fix this in a later step when we train the
# model.
model = \
    AutoModelForSequenceClassification.\
    from_pretrained(
        bert_model,
        num_labels=2)

def compute_metrics(eval_pred):
    logits, labels = eval_pred
    predictions = np.argmax(logits, axis=-1)
    accuracy = evaluate.load("accuracy")
    return accuracy.compute(predictions=predictions, references=labels)

# Initialize the `Trainer`, which is a training and eval loop for
# PyTorch, optimized for `transformers`. 
trainer = \
    Trainer(
        model=model,
        args=TrainingArguments(
            output_dir='./data-NLP-teaching', # Can be deleted later.
            eval_strategy='epoch',
            per_device_train_batch_size=8,
            per_device_eval_batch_size=8,
            num_train_epochs=2,
            weight_decay=0.01),
        train_dataset=tokenized_datasets['train'],
        eval_dataset=tokenized_datasets['test'],
        compute_metrics=compute_metrics)

# Train the model. This step may take several minutes (or hours for
# the full dataset) to complete, depending on the computing power
# available.
trainer.train()

# Evaluate the model.
results = trainer.evaluate()
print(results)
