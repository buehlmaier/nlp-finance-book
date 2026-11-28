# This script shows how you can set up your X API v2 login
# information using Tweepy.
import tweepy

# Load X API authentication data.
exec(open('../code-API-key-tweepy.py').read())

# Set up the Client for X API v2.
client = tweepy.Client(
    bearer_token=bearer_token,
    consumer_key=consumer_key,
    consumer_secret=consumer_secret,
    access_token=access_token,
    access_token_secret=access_token_secret)

# Print the username of your account.
me = client.get_me()
print(me.data.username)

# Print recent tweets from your home timeline.
# Note: Home timeline requires user context (OAuth 1.0a).
timeline = client.get_home_timeline(max_results=10)
if timeline.data:
    for tweet in timeline.data:
        print(tweet.text)
