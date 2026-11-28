# This script connects to a locally running Ollama server and
# obtains a reply from a local LLM. Ollama must be installed
# and running, with a model already downloaded.

import requests

# Ollama runs locally on port 11434 by default.
OLLAMA_URL = 'http://localhost:11434/api/chat'

# Specify the model (must be pulled first via 'ollama pull').
model = 'llama3.2'

# Build conversation history (same structure as cloud APIs).
messages = [
    {'role': 'user',
     'content': 'What are the main risk factors typically '
                'disclosed in SEC 10-K filings?'}]

response = \
    requests.post(
        OLLAMA_URL,
        json={
            'model': model,
            'messages': messages,
            'stream': False})
data = response.json()
print('Model reply:\n', data['message']['content'])
