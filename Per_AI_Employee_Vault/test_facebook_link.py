import sys
import os
sys.path.append(os.path.dirname(__file__))

from Facebook_Integration.facebook_integration import FacebookInstagramIntegration

fb = FacebookInstagramIntegration()
page_id = os.getenv('FACEBOOK_PAGE_ID', '1016012591605792')

message = """📰 Check out this article!

  We're sharing valuable insights about AI automation.

  Read more below 👇"""

link = "https://github.com/anthropics/claude-code"

try:
      result = fb.post_to_facebook_page(page_id, message, link)
      print(f"✅ Post with link created: {result.get('id')}")
except Exception as e:
      print(f"❌ Error: {e}")