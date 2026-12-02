# This script listens to a keyword (e.g. 'python' in the example
# below). For each matching tweet it writes four fields to a file:
# ID, text, author ID, and time.
import tweepy
import json

# Load X API authentication data.
exec(open('../code-API-key-tweepy.py').read())

class MyStreamClient(tweepy.StreamingClient):
    count = 0  # Number of tweets received so far.

    def on_tweet(self, tweet):
        with open('data-streaming-tweets.txt', 'a',
                  encoding='utf-8') as f:
            # Write tweet data as JSON for easier parsing later.
            tweet_data = {
                'id': tweet.id,
                'text': tweet.text,
                'author_id': tweet.author_id,
                'created_at': str(tweet.created_at) if tweet.created_at else None
            }
            f.write(json.dumps(tweet_data) + '\n\n')
        # Stop after 100 tweets. Without this, the stream runs
        # until you interrupt the script.
        self.count += 1
        if self.count >= 100:
            self.disconnect()

    def on_errors(self, errors):
        print(f"Error: {errors}")

# Create a StreamingClient.
mystream = MyStreamClient(bearer_token)

# Delete any existing rules before adding new ones.
rules = mystream.get_rules()
if rules.data:
    rule_ids = [rule.id for rule in rules.data]
    mystream.delete_rules(rule_ids)

# Add a rule to track 'python'.
mystream.add_rules(tweepy.StreamRule('python'))

# Start filtering the stream.
mystream.filter(tweet_fields=['created_at', 'author_id', 'text'])
