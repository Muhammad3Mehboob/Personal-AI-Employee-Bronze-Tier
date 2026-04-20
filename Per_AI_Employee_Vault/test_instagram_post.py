from Facebook_Integration.instagram_integration import InstagramIntegration
import os

ig = InstagramIntegration()
ig_user_id = os.getenv('INSTAGRAM_USER_ID')

# Test single photo post
# Use a direct image URL (not a redirect)
caption = "Test post from AI Employee 🚀 #Test #Automation"
image_url = "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1080&h=1080&fit=crop"

print("Creating Instagram post...")
result = ig.create_instagram_post(ig_user_id, caption, image_url)
print("[SUCCESS] Post created!")
print(f"Post ID: {result.get('id')}")
print(f"\nCheck your Instagram: https://www.instagram.com/bismam33442")