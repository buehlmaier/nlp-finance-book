# This script shows how to stream only selected fields to a file. The
# fields are separated by ' : ' (i.e. space, colon, space) for easier
# parsing later on.
import tweepy

# Load X API authentication data.
exec(open('../code-API-key-tweepy.py').read())

# Define custom listener class that is a derived class from the
# `tweepy.StreamingClient` base class. It writes specific data fields
# from the X stream to a file.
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
        # Clean up the tweet text (remove newlines for single-line output).
        clean_text = ' '.join(tweet.text.split())
        # Write the data to file. UTC time.
        with open('data-streaming-tweets.txt', 'a',
                  encoding='utf-8') as f:
            f.write(
                f"{username} : {followers} : {tweet.created_at} : "
                f"{clean_text}\n")
        # Stop after 100 tweets. Without this, the stream runs
        # until you interrupt the script.
        self.count += 1
        if self.count >= 100:
            self.disconnect()

    def on_errors(self, errors):
        print(f"Error: {errors}")

# Instantiate an object of class `MyStreamClient` (which is a subclass
# of `tweepy.StreamingClient`).
mystream = MyStreamClient(bearer_token)

# Delete any existing rules before adding new ones.
rules = mystream.get_rules()
if rules.data:
    rule_ids = [rule.id for rule in rules.data]
    mystream.delete_rules(rule_ids)

# Add rules to filter tweets that mention select stock index/ETF,
# fixed income index/ETF, or commodities index/ETF. In v2, we use
# StreamRule with OR logic. More tickers and/or keywords could be
# added here.
# Note: v2 streaming rules have different syntax than v1.1 track.
mystream.add_rules(
    tweepy.StreamRule(
        '$SPX OR $SPY OR $ES OR '
        '$DJI OR $DJIA OR $INDU OR $YM OR '
        '$NQ OR $NASDAQ OR $QQQ OR '
        '$TLT OR '
        '$GC OR $GLD OR '
        '$NG OR $WTI'))

# Start filtering the stream.
# Use expansions and user_fields to get user data in a single response,
# avoiding separate API calls that would hit rate limits.
mystream.filter(
    tweet_fields=['created_at', 'author_id', 'text'],
    expansions=['author_id'],
    user_fields=['username', 'public_metrics'])
