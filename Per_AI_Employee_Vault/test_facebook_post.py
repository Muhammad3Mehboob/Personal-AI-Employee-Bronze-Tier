import sys
import os
from pathlib import Path

  # Add parent directory to path
sys.path.append(os.path.dirname(__file__))

from Facebook_Integration.facebook_integration import FacebookInstagramIntegration

  # Initialize
fb = FacebookInstagramIntegration()

  # Get page ID from environment
page_id = os.getenv('FACEBOOK_PAGE_ID', '1016012591605792')

  # Test post
message = """🤖 Test Post from AI Employee

  This is an automated test post to verify Facebook integration.

  Testing complete! ✅

  #AI #Automation #Testing"""

print(f"Posting to Facebook Page: {page_id}")
print(f"Message: {message[:100]}...")

try:
      result = fb.post_to_facebook_page(page_id, message)
      print(f"\n✅ SUCCESS!")
      print(f"Post ID: {result.get('id')}")
      print(f"\nView your post at:")
      print(f"https://facebook.com/{result.get('id')}")
except Exception as e:
      print(f"\n❌ ERROR: {e}")