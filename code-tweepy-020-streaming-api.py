# This script listens on the X stream for the keyword 'python'
# and prints select fields from each tweet, such as name, follower
# count, date, and the tweet itself.
import tweepy

# Load X API authentication data.
exec(open('../code-API-key-tweepy.py').read())

# Define subclass of `tweepy.StreamingClient` to add logic to `on_response`.
# See https://docs.tweepy.org/en/stable/streamingclient.html
class MyStreamClient(tweepy.StreamingClient):
    count = 0  # Number of tweets received so far.

    def on_response(self, response):
        # Use on_response to access both tweet and includes (user data).
        tweet = response.data
        if tweet is None:
            return
        # Get user from the expanded includes.
        users = {u.id: u for u in (response.includes.get('users') or [])}
        user = users.get(tweet.author_id)
        if user:
            username = user.username
            followers = user.public_metrics['followers_count']
        else:
            username = 'unknown'
            followers = 0
        print(f"{username} : {followers} : {tweet.created_at} :")
        # Print the tweet text.
        print(tweet.text)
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
# Use expansions and user_fields to get user data in a single response,
# avoiding separate API calls that would hit rate limits.
mystream.filter(
    tweet_fields=['created_at', 'author_id', 'text'],
    expansions=['author_id'],
    user_fields=['username', 'public_metrics'])
