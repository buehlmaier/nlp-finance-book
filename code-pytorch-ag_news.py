# This code uses PyTorch to wrap a DistilBERT model from Hugging Face
# `transformers` to analyze the AG News dataset. The outputs from the
# `transformers` model (specifically the `last_hidden_state`) are
# further processed through PyTorch layers such as `Dropout` and
# `Linear`. DistilBERT is used as a frozen feature extractor; we only
# train the classification head on top. This is faster than
# fine-tuning the full model and often achieves similar accuracy for
# classification tasks.

import torch
from torch import nn
from torch.utils.data import DataLoader
from transformers import AutoTokenizer, AutoModel
from datasets import load_dataset

# Device configuration. Model and data must live on the same device.
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Load the AG News dataset.
dataset = load_dataset('fancyzhx/ag_news')

# Instantiate the tokenizer and tokenize the dataset. For development
# (to minimize training time), you could first keep only the
# beginning of each split, for example with
# `dataset['train'] = dataset['train'].select(range(1000))`
# and the same for 'test'.
tokenizer = AutoTokenizer.from_pretrained('distilbert-base-uncased')
def tokenize_function(example):
    return \
        tokenizer(
            example['text'],
            padding='max_length',
            truncation=True,
            max_length=128)
tokenized = dataset.map(tokenize_function, batched=True)
# Drop the raw text column and return PyTorch tensors when iterated.
tokenized = tokenized.remove_columns(['text'])
tokenized.set_format('torch')

# Create DataLoaders. `shuffle=True` for training randomizes the order
# each epoch to reduce overfitting; we don't shuffle the test set.
train_loader = DataLoader(tokenized['train'], batch_size=16, shuffle=True)
test_loader  = DataLoader(tokenized['test'],  batch_size=16)

# Load the pre-trained transformer (DistilBERT encoder, no decoder)
# and put it in eval mode so its internal dropout layers are inactive.
# We never update its weights.
transformer = \
    AutoModel.\
    from_pretrained('distilbert-base-uncased').\
    to(device)
transformer.eval()

# Classification head: dropout + a linear layer mapping the 768-dim
# CLS vector to 4 class scores (the AG News categories).
classifier = \
    nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(transformer.config.hidden_size, 4)).\
    to(device)

# Loss and optimizer. `CrossEntropyLoss` expects raw logits (not
# softmax probabilities) and integer class labels. Only the
# classifier's parameters are optimized; the transformer is frozen.
criterion = nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(classifier.parameters(), lr=1e-3)

# Forward pass. The transformer outputs one 768-dim vector per input
# token (so 128 vectors per example). We take only the first one,
# which corresponds to the [CLS] token and summarizes the whole text.
# `torch.no_grad()` skips gradient tracking through the transformer,
# which saves memory and makes the forward pass faster.
def forward(batch):
    with torch.no_grad():
        out = \
            transformer(
                input_ids=batch['input_ids'].to(device),
                attention_mask=batch['attention_mask'].to(device))
    cls_token = out.last_hidden_state[:, 0, :]
    return classifier(cls_token)

# Train the classifier.
for epoch in range(3):
    classifier.train()
    for batch in train_loader:
        logits = forward(batch)
        loss = criterion(logits, batch['label'].to(device))
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

    # Evaluate on the test set at the end of each epoch.
    classifier.eval()
    test_loss, correct, total = 0.0, 0, 0
    with torch.no_grad():
        for batch in test_loader:
            labels = batch['label'].to(device)
            logits = forward(batch)
            test_loss += criterion(logits, labels).item()
            correct   += (logits.argmax(dim=1) == labels).sum().item()
            total     += labels.size(0)
    test_loss /= len(test_loader)
    test_acc   = correct / total
    print(f'Epoch {epoch + 1}: Test Loss: {test_loss:.4f}, Test Acc: {test_acc:.4f}')

# Final test metrics. Duplicates the last epoch's numbers, kept here
# to mirror the closing lines of the Keras version.
print(f'\nTest Loss: {test_loss:.4f}')
print(f'Test Accuracy: {test_acc:.4f}')
