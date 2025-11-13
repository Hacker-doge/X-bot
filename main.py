import tweepy
from dotenv import load_dotenv 
import os
from google import genai
import requests
from io import BytesIO
import random

# Load environment variables
load_dotenv()

prompt = os.getenv("prompt")

def verify_credentials():
    """Verify Twitter credentials are valid"""
    try:
        auth = tweepy.OAuth1UserHandler(
            os.getenv("CONSUMER_KEY"),
            os.getenv("CONSUMER_SECRET"),
            os.getenv("ACCESS_TOKEN"),
            os.getenv("ACCESS_TOKEN_SECRET")
        )
        api = tweepy.API(auth)
        user = api.verify_credentials()
        print(f"✅ Authenticated as: @{user.screen_name}\n")
        return True
    except Exception as e:
        print(f"❌ Credential verification failed: {e}")
        return False

def get_client():
    """Get authenticated Twitter client"""
    if not verify_credentials():
        print("Please check your credentials in .env file!")
        exit(1)
    
    client = tweepy.Client(
        consumer_key=os.getenv("CONSUMER_KEY"), 
        consumer_secret=os.getenv("CONSUMER_SECRET"),
        access_token=os.getenv("ACCESS_TOKEN"),
        access_token_secret=os.getenv("ACCESS_TOKEN_SECRET"),
    )
    return client

def get_api():
    """Get tweepy API for media upload"""
    auth = tweepy.OAuth1UserHandler(
        os.getenv("CONSUMER_KEY"),
        os.getenv("CONSUMER_SECRET"),
        os.getenv("ACCESS_TOKEN"),
        os.getenv("ACCESS_TOKEN_SECRET")
    )
    return tweepy.API(auth)

def upload_image_from_url(api, image_url):
    """Download image from URL and upload to Twitter"""
    try:
        print(f"📸 Downloading image from: {image_url}")
        
        # Download image
        response = requests.get(image_url, timeout=10)
        response.raise_for_status()
        
        # Check if it's an image
        content_type = response.headers.get('content-type', '')
        if 'image' not in content_type:
            print(f"⚠️ URL doesn't point to an image. Content-Type: {content_type}")
            return None
        
        # Get image data
        image_data = BytesIO(response.content)
        
        # Upload media
        media = api.media_upload(filename="image.jpg", file=image_data)
        print(f"✅ Image uploaded! Media ID: {media.media_id}")
        return media.media_id
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error downloading image: {e}")
        return None
    except Exception as e:
        print(f"❌ Error uploading image: {e}")
        return None

def create_tweet(client, api, text, image_url=None):
    """Post a tweet with optional image from URL"""
    try:
        media_id = None
        
        # If image URL provided, download and upload it
        if image_url:
            media_id = upload_image_from_url(api, image_url)
        
        # Post tweet with or without media
        if media_id:
            response = client.create_tweet(text=text, media_ids=[media_id])
        else:
            response = client.create_tweet(text=text)
        
        print(f"✅ Tweet posted! ID: {response.data['id']}")
        print(f"🔗 View at: https://twitter.com/i/web/status/{response.data['id']}")
        return True
        
    except Exception as e:
        print(f"❌ Error posting tweet: {e}")
        return False

def generate_ai_content():
    """Generate content using Google AI"""
    api_key = os.getenv("GEN_AI")
    if not api_key:
        print("❌ GEN_AI not found in .env file!")
        return None
    
    try:
        client = genai.Client(api_key=api_key)
        print("🤖 Generating content with Gemini...")
        response = client.models.generate_content(
            model="gemini-2.0-flash-exp", 
            contents= prompt
        )
        return response.text
    except Exception as e:
        print(f"❌ Google AI Error: {e}")
        return None

if __name__ == "__main__":
    # Generate AI content
    tweet_text = generate_ai_content()
    if not tweet_text:
        exit(1)
    
    print(f"📝 Generated text: {tweet_text}\n")
    
    # Get Twitter clients
    client = get_client()
    api = get_api()
    
    # Example image URL (replace with your own or set to None for no image)
    image_url = [
    "https://pbs.twimg.com/media/G45qTw7aIAAe82k.jpg",
    "https://pbs.twimg.com/media/G4rQJxjXMAAUzHV.jpg",
    "https://pbs.twimg.com/media/G4B_CpoXkAAcpSA.jpg",
    "https://pbs.twimg.com/media/GjsPEDAXEAA64Hx.jpg",
    "https://pbs.twimg.com/media/G5Jj5fvagAAdygE.jpg",
    ]
    random_image = random.choice(image_url)
    # Add as many as you want!

    
    # Or use a specific image:
    # image_url = "https://example.com/your-image.jpg"
    
    # Or tweet without image:
    # image_url = None
    
    # Post to Twitter
    create_tweet(client, api, tweet_text, image_url=random_image)