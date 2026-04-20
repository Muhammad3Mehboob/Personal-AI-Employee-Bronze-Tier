import requests
from requests_oauthlib import OAuth1
import os
from dotenv import load_dotenv

load_dotenv(override=True)

api_key = os.getenv('TWITTER_API_KEY')
api_secret = os.getenv('TWITTER_API_SECRET')
access_token = os.getenv('TWITTER_ACCESS_TOKEN')
access_token_secret = os.getenv('TWITTER_ACCESS_TOKEN_SECRET')

  # Create OAuth1 auth
auth = OAuth1(api_key, api_secret, access_token, access_token_secret)

  # Create tweet
url = 'https://api.twitter.com/2/tweets'
payload = {
      'text': 'Test tweet from AI Employee! 🚀 #Test #Automation'
  }

print('Creating tweet...')
response = requests.post(url, auth=auth, json=payload)

print(f'Status: {response.status_code}')
if response.status_code == 201:
      tweet_data = response.json()['data']
      print('[SUCCESS] Tweet posted!')
      print(f"Tweet ID: {tweet_data.get('id')}")
      print(f"Text: {tweet_data.get('text')}")
      print(f"\nView tweet at: https://twitter.com/i/web/status/{tweet_data.get('id')}")
else:
      print(f'[FAILED] {response.text}')