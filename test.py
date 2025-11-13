import tweepy
from dotenv import load_dotenv
import os

load_dotenv()

print("🔍 Testing Twitter credentials...\n")

# Print masked credentials
print(f"CONSUMER_KEY: {os.getenv('CONSUMER_KEY')[:10]}..." if os.getenv('CONSUMER_KEY') else "❌ MISSING")
print(f"CONSUMER_SECRET: {os.getenv('CONSUMER_SECRET')[:10]}..." if os.getenv('CONSUMER_SECRET') else "❌ MISSING")
print(f"ACCESS_TOKEN: {os.getenv('ACCESS_TOKEN')[:10]}..." if os.getenv('ACCESS_TOKEN') else "❌ MISSING")
print(f"ACCESS_TOKEN_SECRET: {os.getenv('ACCESS_TOKEN_SECRET')[:10]}..." if os.getenv('ACCESS_TOKEN_SECRET') else "❌ MISSING")
print()

# Test OAuth 1.0a authentication
try:
    auth = tweepy.OAuth1UserHandler(
        os.getenv("CONSUMER_KEY"),
        os.getenv("CONSUMER_SECRET"),
        os.getenv("ACCESS_TOKEN"),
        os.getenv("ACCESS_TOKEN_SECRET")
    )
    api = tweepy.API(auth)
    user = api.verify_credentials()
    print(f"✅ OAuth 1.0a Authentication: SUCCESS")
    print(f"✅ Logged in as: @{user.screen_name}")
    print()
except Exception as e:
    print(f"❌ OAuth 1.0a Authentication: FAILED")
    print(f"Error: {e}\n")
    exit(1)

# Test if we can post tweets
try:
    client = tweepy.Client(
        consumer_key=os.getenv("CONSUMER_KEY"),
        consumer_secret=os.getenv("CONSUMER_SECRET"),
        access_token=os.getenv("ACCESS_TOKEN"),
        access_token_secret=os.getenv("ACCESS_TOKEN_SECRET"),
    )
    
    # Try to get authenticated user (doesn't post anything)
    me = client.get_me()
    print(f"✅ Client API: SUCCESS")
    print(f"✅ User ID: {me.data.id}")
    print(f"✅ Username: {me.data.username}")
    print()
    
    # Test posting (you can uncomment this when ready)
    response = input("Do you want to test posting a tweet? (yes/no): ")
    if response.lower() == 'yes':
        test_tweet = client.create_tweet(text="Testing my Twitter bot! 🤖")
        print(f"✅ Tweet posted successfully! ID: {test_tweet.data['id']}")
        print(f"🔗 https://twitter.com/i/web/status/{test_tweet.data['id']}")
    
except tweepy.errors.Forbidden as e:
    print(f"❌ 403 Forbidden Error")
    print(f"Error: {e}")
    print("\n🔧 This means:")
    print("1. Your app permissions are NOT set to 'Read and Write'")
    print("2. OR you didn't regenerate tokens AFTER changing permissions")
    print("\nFix:")
    print("- Go to developer portal → Settings → User authentication settings")
    print("- Confirm it says 'Read and Write'")
    print("- Go to Keys and tokens → Regenerate Access Token and Secret")
    print("- Update your .env file with NEW tokens")
except Exception as e:
    print(f"❌ Client API: FAILED")
    print(f"Error: {e}")
