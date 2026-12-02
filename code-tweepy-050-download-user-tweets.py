# X API v2 allows access to a user's recent tweets via the user
# timeline endpoint. This method retrieves at most the 3,200 most
# recent tweets of a user. For older tweets, use full-archive
# search instead: search_all_tweets with a query like
# 'from:username'.
import tweepy
import csv

# X user you want to download.
username = 'StockCats'

# Load X API authentication data.
exec(open('../code-API-key-tweepy.py').read())

# Set up the Client for X API v2.
client = tweepy.Client(
    bearer_token=bearer_token,
    wait_on_rate_limit=True)  # Automatically wait when rate limited.

# Get the user ID from the username.
user = client.get_user(username=username)
if not user.data:
    print(f"User {username} not found.")
    exit()
user_id = user.data.id

# Initialize a list to hold the tweets.
alltweets = []

# Use a Paginator to automatically handle pagination.
# max_results can be up to 100 per request for user tweets.
# Note: This retrieves at most 3,200 recent tweets (API limit).
for tweet in tweepy.Paginator(
        client.get_users_tweets,
        id=user_id,
        max_results=100,
        tweet_fields=['created_at', 'text']).flatten():
    alltweets.append(tweet)
    if len(alltweets) % 100 == 0:
        print(f"...{len(alltweets)} tweets downloaded so far")

print(f"Total tweets downloaded: {len(alltweets)}")

# Use list comprehension to transform the tweets into a 2D array
# (list of row objects) that will populate the CSV file.
outtweets = \
    [[tweet.id, tweet.created_at, tweet.text]
     for tweet in alltweets]

# Write to CSV file.
with open(f'data-{username}-tweets.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(["id", "created_at", "text"])  # Column names.
    writer.writerows(outtweets)

print(f"Saved to data-{username}-tweets.csv")
