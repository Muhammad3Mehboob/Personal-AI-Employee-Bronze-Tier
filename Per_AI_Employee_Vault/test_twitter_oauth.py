import requests
from requests_oauthlib import OAuth1
import os
from dotenv import load_dotenv

load_dotenv(override=True)

api_key = os.getenv('TWITTER_API_KEY')
api_secret = os.getenv('TWITTER_API_SECRET')
access_token = os.getenv('TWITTER_ACCESS_TOKEN')
access_token_secret = os.getenv('TWITTER_ACCESS_TOKEN_SECRET')

print('Testing OAuth 1.0a credentials...')

# Create OAuth1 auth
auth = OAuth1(api_key, api_secret, access_token, access_token_secret)

# Test by getting authenticated user info
response = requests.get(
    'https://api.twitter.com/2/users/me',
    auth=auth
)

print(f'Status: {response.status_code}')
if response.status_code == 200:
    user_data = response.json()['data']
    print('[SUCCESS] OAuth credentials are valid')
    print(f"Username: @{user_data.get('username')}")
    print(f"Name: {user_data.get('name')}")
    print(f"User ID: {user_data.get('id')}")
elif response.status_code == 401:
    print('[FAILED] OAuth credentials are invalid or expired')
    print()
    print('To get new Twitter API credentials:')
    print('1. Go to: https://developer.twitter.com/en/portal/projects-and-apps')
    print('2. Select your app (or create a new one)')
    print('3. Go to "Keys and tokens" tab')
    print('4. Regenerate:')
    print('   - API Key and Secret')
    print('   - Access Token and Secret')
    print('5. Update .env file with new credentials:')
    print('   TWITTER_API_KEY=your_new_api_key')
    print('   TWITTER_API_SECRET=your_new_api_secret')
    print('   TWITTER_ACCESS_TOKEN=your_new_access_token')
    print('   TWITTER_ACCESS_TOKEN_SECRET=your_new_access_token_secret')
    print()
    print('Note: Make sure your app has "Read and Write" permissions')
else:
    print(f'[FAILED] {response.text}')
