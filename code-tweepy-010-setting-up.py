# This script shows how you can set up your X API v2 login
# information using Tweepy.
import tweepy

# Load X API authentication data.
exec(open('../code-API-key-tweepy.py').read())

# Set up the Client for X API v2. The Bearer Token is enough for
# reading public data.
client = tweepy.Client(bearer_token=bearer_token)

# Look up a user. Print the username and the number of followers.
user = client.get_user(
    username='StockCats', user_fields=['public_metrics'])
print(user.data.username)
print(user.data.public_metrics['followers_count'])

# Print the five most recent tweets of this user.
tweets = client.get_users_tweets(user.data.id, max_results=5)
if tweets.data:
    for tweet in tweets.data:
        print(tweet.text)
