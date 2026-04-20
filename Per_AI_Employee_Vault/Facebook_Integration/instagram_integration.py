"""
Instagram Integration for AI Employee

This module provides specialized integration with Instagram Business accounts
using the Facebook Graph API to post messages, stories, and generate summaries.
"""

import os
import requests
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    # Load .env from parent directory (Per_AI_Employee_Vault)
    env_path = Path(__file__).parent.parent / '.env'
    load_dotenv(dotenv_path=env_path)
except ImportError:
    pass  # python-dotenv not installed, continue without it


class InstagramIntegration:
    """
    Handles Instagram Business account integration for the AI Employee.
    Provides functionality to post to Instagram and generate summaries.
    """

    def __init__(self, access_token: str = None, app_id: str = None, app_secret: str = None):
        """
        Initialize the Instagram integration.

        Args:
            access_token: Facebook Page access token (needed for Instagram Business)
            app_id: Facebook App ID
            app_secret: Facebook App Secret
        """
        self.access_token = access_token or os.getenv('FACEBOOK_ACCESS_TOKEN')
        self.app_id = app_id or os.getenv('FACEBOOK_APP_ID')
        self.app_secret = app_secret or os.getenv('FACEBOOK_APP_SECRET')
        self.base_url = 'https://graph.facebook.com/v19.0'

        # Set up logging - use direct logger configuration (works even after basicConfig is called)
        log_dir = Path(__file__).parent.parent / 'AI_Employee_Vault' / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.INFO)
        # Clear existing handlers to avoid duplicates
        self.logger.handlers = []
        fh = logging.FileHandler(log_dir / f'instagram_integration_{datetime.now().strftime("%Y%m%d")}.log')
        fh.setLevel(logging.INFO)
        fh.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
        self.logger.addHandler(fh)
        sh = logging.StreamHandler()
        sh.setLevel(logging.INFO)
        sh.setFormatter(logging.Formatter('%(message)s'))
        self.logger.addHandler(sh)

        if not self.access_token:
            self.logger.warning("Facebook access token not provided. Instagram features will be disabled.")

    def get_instagram_account_info(self, ig_user_id: str) -> Dict:
        """
        Get information about an Instagram Business account.

        Args:
            ig_user_id: Instagram User ID

        Returns:
            Dictionary containing account information
        """
        if not self.access_token:
            raise ValueError("Facebook access token is required")

        url = f"{self.base_url}/{ig_user_id}"
        params = {
            'access_token': self.access_token,
            'fields': 'username,name,biography,followers_count,follows_count,media_count,profile_picture_url'
        }

        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            self.logger.error(f"Error getting Instagram account info: {str(e)}")
            raise

    def create_instagram_post(self, ig_user_id: str, caption: str,
                             image_url: str = None, image_path: str = None,
                             location_id: str = None) -> Dict:
        """
        Create an Instagram post (photo).

        Args:
            ig_user_id: Instagram User ID
            caption: Caption for the post
            image_url: URL of the image to post
            image_path: Path to local image file
            location_id: Optional Facebook Page location ID to tag

        Returns:
            Dictionary containing creation status
        """
        if not self.access_token:
            raise ValueError("Facebook access token is required")

        # First, create the media object
        if image_url:
            creation_params = {
                'image_url': image_url,
                'caption': caption,
                'access_token': self.access_token
            }
            if location_id:
                creation_params['location_id'] = location_id
            media_type = 'image'
        elif image_path:
            # For local images, we need to first upload to Facebook and then create the media object
            uploaded_photo = self._upload_photo_to_facebook_for_instagram(ig_user_id.split('_')[0], image_path, caption)
            creation_params = {
                'image_id': uploaded_photo['id'],
                'caption': caption,
                'access_token': self.access_token
            }
            if location_id:
                creation_params['location_id'] = location_id
            media_type = 'image'
        else:
            raise ValueError("Either image_url or image_path must be provided")

        creation_url = f"{self.base_url}/{ig_user_id}/media"

        try:
            response = requests.post(creation_url, params=creation_params)
            if response.status_code != 200:
                error_detail = response.json() if response.text else {}
                self.logger.error(f"Instagram API error: {error_detail}")
            response.raise_for_status()
            result = response.json()

            # Now publish the media
            publish_params = {
                'creation_id': result['id'],
                'access_token': self.access_token
            }
            publish_url = f"{self.base_url}/{ig_user_id}/media_publish"

            publish_response = requests.post(publish_url, params=publish_params)
            publish_response.raise_for_status()
            publish_result = publish_response.json()

            self.logger.info(f"Successfully created Instagram post: {publish_result.get('id', 'unknown')}")
            return publish_result
        except requests.RequestException as e:
            self.logger.error(f"Error creating Instagram post: {str(e)}")
            raise

    def create_instagram_carousel(self, ig_user_id: str, caption: str,
                                children_media_ids: List[str]) -> Dict:
        """
        Create an Instagram carousel post.

        Args:
            ig_user_id: Instagram User ID
            caption: Caption for the carousel
            children_media_ids: List of media IDs to include in the carousel

        Returns:
            Dictionary containing creation status
        """
        if not self.access_token:
            raise ValueError("Facebook access token is required")

        # Create the container for the carousel
        container_params = {
            'caption': caption,
            'children': ','.join(children_media_ids),
            'access_token': self.access_token
        }
        container_url = f"{self.base_url}/{ig_user_id}/media"

        try:
            response = requests.post(container_url, params=container_params)
            response.raise_for_status()
            result = response.json()

            # Now publish the carousel
            publish_params = {
                'creation_id': result['id'],
                'access_token': self.access_token
            }
            publish_url = f"{self.base_url}/{ig_user_id}/media_publish"

            publish_response = requests.post(publish_url, params=publish_params)
            publish_response.raise_for_status()
            publish_result = publish_response.json()

            self.logger.info(f"Successfully created Instagram carousel: {publish_result.get('id', 'unknown')}")
            return publish_result
        except requests.RequestException as e:
            self.logger.error(f"Error creating Instagram carousel: {str(e)}")
            raise

    def create_instagram_story(self, ig_user_id: str, image_url: str = None,
                              image_path: str = None, link: str = None) -> Dict:
        """
        Create an Instagram story.

        Args:
            ig_user_id: Instagram User ID
            image_url: URL of the image for the story
            image_path: Path to local image file for the story
            link: Optional link to include in the story

        Returns:
            Dictionary containing creation status
        """
        if not self.access_token:
            raise ValueError("Facebook access token is required")

        if image_url:
            story_params = {
                'image_url': image_url,
                'access_token': self.access_token
            }
        elif image_path:
            # Upload the image first
            uploaded_photo = self._upload_photo_to_facebook_for_instagram(ig_user_id.split('_')[0], image_path, "Story image")
            story_params = {
                'image_id': uploaded_photo['id'],
                'access_token': self.access_token
            }
        else:
            raise ValueError("Either image_url or image_path must be provided")

        if link:
            story_params['link'] = link

        story_url = f"{self.base_url}/{ig_user_id}/media"

        try:
            response = requests.post(story_url, params=story_params)
            response.raise_for_status()
            result = response.json()

            # Now publish the story
            publish_params = {
                'creation_id': result['id'],
                'access_token': self.access_token
            }
            publish_url = f"{self.base_url}/{ig_user_id}/media_publish"

            publish_response = requests.post(publish_url, params=publish_params)
            publish_response.raise_for_status()
            publish_result = publish_response.json()

            self.logger.info(f"Successfully created Instagram story: {publish_result.get('id', 'unknown')}")
            return publish_result
        except requests.RequestException as e:
            self.logger.error(f"Error creating Instagram story: {str(e)}")
            raise

    def _upload_photo_to_facebook_for_instagram(self, page_id: str, image_path: str, caption: str = "") -> Dict:
        """
        Upload a photo to Facebook to be used for Instagram.

        Args:
            page_id: Facebook Page ID
            image_path: Path to the image file
            caption: Caption for the photo

        Returns:
            Dictionary containing upload information
        """
        if not self.access_token:
            raise ValueError("Facebook access token is required")

        # Upload the photo to Facebook
        upload_url = f"{self.base_url}/{page_id}/photos"
        params = {'access_token': self.access_token, 'published': 'false'}  # Don't publish to Facebook feed

        with open(image_path, 'rb') as image_file:
            files = {'source': image_file}
            if caption:
                params['caption'] = caption

            try:
                response = requests.post(upload_url, params=params, files=files)
                response.raise_for_status()

                result = response.json()
                self.logger.info(f"Successfully uploaded photo to Facebook for Instagram: {result.get('id', 'unknown')}")
                return result
            except requests.RequestException as e:
                self.logger.error(f"Error uploading photo to Facebook for Instagram: {str(e)}")
                raise

    def get_recent_instagram_posts(self, ig_user_id: str, limit: int = 10) -> List[Dict]:
        """
        Get recent Instagram posts from the account.

        Args:
            ig_user_id: Instagram User ID
            limit: Number of posts to retrieve (default 10)

        Returns:
            List of recent posts
        """
        if not self.access_token:
            raise ValueError("Facebook access token is required")

        url = f"{self.base_url}/{ig_user_id}/media"
        params = {
            'access_token': self.access_token,
            'fields': 'id,caption,media_type,media_url,permalink,timestamp,username',
            'limit': limit
        }

        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json().get('data', [])
        except requests.RequestException as e:
            self.logger.error(f"Error getting recent Instagram posts: {str(e)}")
            raise

    def get_instagram_post_insights(self, ig_media_id: str, metric: str = 'engagement,impressions,reach') -> Dict:
        """
        Get insights for an Instagram media post.

        Args:
            ig_media_id: Instagram media ID
            metric: Comma-separated list of metrics to retrieve

        Returns:
            Dictionary containing insights data
        """
        if not self.access_token:
            raise ValueError("Facebook access token is required")

        url = f"{self.base_url}/{ig_media_id}/insights"
        params = {
            'access_token': self.access_token,
            'metric': metric
        }

        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            self.logger.error(f"Error getting Instagram post insights: {str(e)}")
            raise

    def get_account_insights(self, ig_user_id: str, period: str = 'day',
                           metrics: str = 'impressions,reach,profile_views,website_clicks') -> Dict:
        """
        Get account-level insights for an Instagram Business account.

        Args:
            ig_user_id: Instagram User ID
            period: Period for insights ('day', 'week', 'days_28', 'month', 'lifetime')
            metrics: Comma-separated list of metrics to retrieve

        Returns:
            Dictionary containing account insights
        """
        if not self.access_token:
            raise ValueError("Facebook access token is required")

        url = f"{self.base_url}/{ig_user_id}/insights"
        params = {
            'access_token': self.access_token,
            'metric': metrics,
            'period': period
        }

        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            self.logger.error(f"Error getting Instagram account insights: {str(e)}")
            raise

    def generate_engaging_caption(self, business_update: str, hashtags: List[str] = None) -> str:
        """
        Generate an engaging Instagram caption from a business update.

        Args:
            business_update: Raw business update text
            hashtags: Optional list of hashtags to include

        Returns:
            Formatted Instagram caption
        """
        # This is a simplified version - in a real implementation,
        # this would use Claude Code to generate engaging content
        base_caption = f"{business_update}\n\nWhat are your thoughts? Let us know in the comments! 💬"

        if hashtags:
            hashtag_str = ' '.join([f"#{tag}" for tag in hashtags])
            base_caption += f"\n\n{hashtag_str}"

        return base_caption

    def create_instagram_weekly_summary(self, ig_user_id: str) -> str:
        """
        Generate a weekly Instagram performance summary.

        Args:
            ig_user_id: Instagram User ID

        Returns:
            Formatted weekly summary report
        """
        try:
            # Get account insights for the week
            insights = self.get_account_insights(ig_user_id, period='week')

            # Get recent posts
            recent_posts = self.get_recent_instagram_posts(ig_user_id, limit=5)

            summary = f"""
# Instagram Weekly Summary - {datetime.now().strftime('%Y-%m-%d')}

## Account Performance
- Followers: [TO BE IMPLEMENTED - Would fetch from account info]
- Profile Views: [TO BE IMPLEMENTED]
- Website Clicks: [TO BE IMPLEMENTED]
- Reach: [TO BE IMPLEMENTED]
- Impressions: [TO BE IMPLEMENTED]

## Recent Posts (Last 5)
"""
            for i, post in enumerate(recent_posts, 1):
                post_insights = self.get_instagram_post_insights(post['id'])
                summary += f"""
{i}. {post.get('caption', 'No caption')[:50]}...
   - Date: {post.get('timestamp', 'N/A')}
   - Type: {post.get('media_type', 'N/A')}
   - Engagement: [TO BE IMPLEMENTED]
   - Reach: [TO BE IMPLEMENTED]
"""

            summary += f"""
## Highlights
- Top performing post: [TO BE IMPLEMENTED]
- Best engagement time: [TO BE IMPLEMENTED]
- Most popular content type: [TO BE IMPLEMENTED]

## Recommendations
- Content strategy adjustments: [TO BE IMPLEMENTED]
- Optimal posting times: [TO BE IMPLEMENTED]
- Hashtag performance: [TO BE IMPLEMENTED]

Generated by AI Employee Instagram Integration
            """
            return summary.strip()
        except Exception as e:
            self.logger.error(f"Error creating Instagram weekly summary: {str(e)}")
            raise


def main():
    """
    Main function for testing the Instagram integration.
    """
    # Initialize the integration
    ig = InstagramIntegration()

    print("Instagram Integration Module")
    print("============================")
    print("Running in REAL MODE")
    print()

    # Verify credentials
    if ig.access_token:
        print("[SUCCESS] Instagram access token loaded")
        print(f"  Token: {'*' * 20}...{ig.access_token[-10:]}")

        # Test connection by getting Instagram account info
        ig_user_id = os.getenv("INSTAGRAM_USER_ID")
        if ig_user_id:
            try:
                account_info = ig.get_instagram_account_info(ig_user_id)
                print(f"[SUCCESS] Connected to Instagram Business Account")
                print(f"  Username: {account_info.get('username', 'Unknown')}")
                print(f"  Name: {account_info.get('name', 'N/A')}")
                print(f"  User ID: {ig_user_id}")
            except Exception as e:
                print(f"[FAILED] Error connecting to Instagram: {str(e)}")
        else:
            print("[WARNING] INSTAGRAM_USER_ID not set in .env")
    else:
        print("[WARNING] Instagram access token not configured")
        print("  Set FACEBOOK_ACCESS_TOKEN in .env file")

    print()
    print("Integration ready for real API operations:")
    print("  - Create Instagram posts")
    print("  - Create Instagram carousels")
    print("  - Create Instagram stories")
    print("  - Get recent posts and insights")


if __name__ == "__main__":
    main()