# This script connects to OpenRouter through the OpenRouter API and
# obtains a reply from one of the free LLM models. You can obtain a
# free API key from https://openrouter.ai/settings/keys, then enter
# the API key into the file named `code-API-key-openrouter.txt`.

import requests

# Read API key from file or paste as text string, for example:
# API_KEY = 'paste_here'
with open('../code-API-key-openrouter.txt', 'r') as f: 
    API_KEY = f.read().strip()

# You change the LLM model here.
model = 'openrouter/free'

# Example history: You can build it in a loop.
messages = [
    {'role': 'user',
     'content': 'First question: What is the capital of the UK?'},
    {'role': 'assistant',
     'content': 'London.'}, # From previous response.
    {'role': 'user',
     'content': 'Thanks, second question: And Spain?'}] # New prompt.

# # You can instead use a trick question (by uncommenting the
# # following lines):
# messages = [
#     {'role': 'user',
#      'content':
#      'I want to wash my car. ' +
#      'The car wash is just 50 meters away. ' +
#      'Should I walk or drive?'}]

response = requests.post(
    'https://openrouter.ai/api/v1/chat/completions',
    headers={
        'Authorization': f'Bearer {API_KEY}',
        'Content-Type': 'application/json'},
    json={
        'model': model,
        'messages': messages})

data = response.json()['choices'][0]['message'] 
print(
    'Model reasoning:\n',
    data['reasoning'],
    '\n',
    sep = '')
print(
    'Model reply:\n',
    data['content'],
    sep = '')
