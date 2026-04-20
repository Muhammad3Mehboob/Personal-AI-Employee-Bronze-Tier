import requests
import os
import json
from dotenv import load_dotenv

# Load .env file
load_dotenv(override=True)

access_token = os.getenv('LINKEDIN_ACCESS_TOKEN')
person_id = os.getenv('LINKEDIN_PERSON_ID')

# First, test if token is valid and get the correct person ID
print("Testing LinkedIn access token...")
test_url = 'https://api.linkedin.com/v2/userinfo'
test_headers = {
    'Authorization': f'Bearer {access_token}',
    'LinkedIn-Version': '202304'
}
test_response = requests.get(test_url, headers=test_headers)

if test_response.status_code == 401:
    print("\n[ERROR] LinkedIn access token is expired or invalid")
    print("\nTo get a new access token:")
    print("1. Go to: https://www.linkedin.com/developers/apps")
    print("2. Select your app (or create one)")
    print("3. Go to 'Auth' tab")
    print("4. Request access token with 'w_member_social' scope")
    print("5. Copy the new token to .env file as LINKEDIN_ACCESS_TOKEN")
    print("\nNote: LinkedIn tokens expire after 60 days")
    exit(1)

print(f"[SUCCESS] Token is valid")
user_info = test_response.json()
print(f"User: {user_info.get('name')}")
print(f"Email: {user_info.get('email')}")

# Use the 'sub' field as the person ID (not the numeric ID)
correct_person_id = user_info.get('sub')
print(f"Person ID (sub): {correct_person_id}")

# Now create the post
url = 'https://api.linkedin.com/v2/ugcPosts'
headers = {
    'Authorization': f'Bearer {access_token}',
    'Content-Type': 'application/json',
    'X-Restli-Protocol-Version': '2.0.0',
    'LinkedIn-Version': '202304'
}

payload = {
    'author': f'urn:li:person:{correct_person_id}',  # Use sub from userinfo
    'lifecycleState': 'PUBLISHED',
    'specificContent': {
        'com.linkedin.ugc.ShareContent': {
            'shareCommentary': {
                'text': 'Test from AI Employee! 🚀 #Test #Automation'
            },
            'shareMediaCategory': 'NONE'
        }
    },
    'visibility': {
        'com.linkedin.ugc.MemberNetworkVisibility': 'PUBLIC'
    }
}

print("\nCreating LinkedIn post...")
response = requests.post(url, headers=headers, json=payload)

if response.status_code == 201:
    result = response.json()
    print(f"[SUCCESS] Post created!")
    print(f"Post ID: {result.get('id')}")
    print(f"\nCheck your LinkedIn profile to see the post")
else:
    print(f"[FAILED] Status: {response.status_code}")
    print(f"Error: {response.text}")