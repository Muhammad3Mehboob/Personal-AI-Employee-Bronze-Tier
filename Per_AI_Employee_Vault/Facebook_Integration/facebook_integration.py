"""
Facebook and Instagram Integration for AI Employee

This module provides integration with Facebook and Instagram APIs
to post messages and generate summaries for business promotion.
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


class FacebookInstagramIntegration:
    """
    Handles Facebook and Instagram integration for the AI Employee.
    Provides functionality to post messages and generate summaries.
    """

    def __init__(self, access_token: str = None, app_id: str = None, app_secret: str = None):
        """
        Initialize the Facebook/Instagram integration.

        Args:
            access_token: Facebook Page access token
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
        fh = logging.FileHandler(log_dir / f'facebook_integration_{datetime.now().strftime("%Y%m%d")}.log')
        fh.setLevel(logging.INFO)
        fh.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
        self.logger.addHandler(fh)
        sh = logging.StreamHandler()
        sh.setLevel(logging.INFO)
        sh.setFormatter(logging.Formatter('%(message)s'))
        self.logger.addHandler(sh)

        if not self.access_token:
            self.logger.warning("Facebook access token not provided. Some features will be disabled.")

    def get_page_info(self, page_id: str) -> Dict:
        """
        Get information about a Facebook page.

        Args:
            page_id: Facebook page ID

        Returns:
            Dictionary containing page information
        """
        if not self.access_token:
            raise ValueError("Facebook access token is required")

        url = f"{self.base_url}/{page_id}"
        params = {
            'access_token': self.access_token,
            'fields': 'name,about,fan_count,category'
        }

        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            self.logger.error(f"Error getting page info: {str(e)}")
            raise

    def post_to_facebook_page(self, page_id: str, message: str, link: str = None,
                             image_urls: List[str] = None) -> Dict:
        """
        Post a message to a Facebook page.

        Args:
            page_id: Facebook page ID
            message: Message to post
            link: Optional link to include in the post
            image_urls: Optional list of image URLs to include in the post

        Returns:
            Dictionary containing post information
        """
        if not self.access_token:
            raise ValueError("Facebook access token is required")

        url = f"{self.base_url}/{page_id}/feed"
        params = {
            'access_token': self.access_token,
            'message': message
        }

        if link:
            params['link'] = link

        try:
            response = requests.post(url, params=params)
            response.raise_for_status()

            result = response.json()
            self.logger.info(f"Successfully posted to Facebook page {page_id}: {result.get('id', 'unknown')}")
            return result
        except requests.RequestException as e:
            self.logger.error(f"Error posting to Facebook: {str(e)}")
            raise

    def upload_photo_to_facebook(self, page_id: str, image_path: str, caption: str = "") -> Dict:
        """
        Upload a photo to a Facebook page.

        Args:
            page_id: Facebook page ID
            image_path: Path to the image file
            caption: Caption for the photo

        Returns:
            Dictionary containing upload information
        """
        if not self.access_token:
            raise ValueError("Facebook access token is required")

        # First, upload the photo
        upload_url = f"{self.base_url}/{page_id}/photos"
        params = {'access_token': self.access_token}

        with open(image_path, 'rb') as image_file:
            files = {'source': image_file}
            if caption:
                params['caption'] = caption

            try:
                response = requests.post(upload_url, params=params, files=files)
                response.raise_for_status()

                result = response.json()
                self.logger.info(f"Successfully uploaded photo to Facebook page {page_id}: {result.get('id', 'unknown')}")
                return result
            except requests.RequestException as e:
                self.logger.error(f"Error uploading photo to Facebook: {str(e)}")
                raise

    def post_to_instagram_business_account(self, ig_user_id: str, caption: str,
                                         image_url: str = None, image_path: str = None) -> Dict:
        """
        Post to an Instagram Business Account.

        Args:
            ig_user_id: Instagram User ID
            caption: Caption for the post
            image_url: URL of the image to post (optional if image_path is provided)
            image_path: Path to local image file (optional if image_url is provided)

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
            media_type = 'image'
        elif image_path:
            # For local images, we need to first upload to Facebook and then create the media object
            uploaded_photo = self.upload_photo_to_facebook(ig_user_id.split('_')[0], image_path, caption)
            creation_params = {
                'image_id': uploaded_photo['id'],
                'caption': caption,
                'access_token': self.access_token
            }
            media_type = 'image'
        else:
            raise ValueError("Either image_url or image_path must be provided")

        creation_url = f"{self.base_url}/{ig_user_id}/media"

        try:
            response = requests.post(creation_url, params=creation_params)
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

            self.logger.info(f"Successfully posted to Instagram: {publish_result.get('id', 'unknown')}")
            return publish_result
        except requests.RequestException as e:
            self.logger.error(f"Error posting to Instagram: {str(e)}")
            raise

    def get_instagram_insights(self, ig_media_id: str) -> Dict:
        """
        Get insights for an Instagram media post.

        Args:
            ig_media_id: Instagram media ID

        Returns:
            Dictionary containing insights data
        """
        if not self.access_token:
            raise ValueError("Facebook access token is required")

        url = f"{self.base_url}/{ig_media_id}/insights"
        params = {
            'access_token': self.access_token,
            'metric': 'engagement,impressions,reach,saved'
        }

        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            self.logger.error(f"Error getting Instagram insights: {str(e)}")
            raise

    def generate_post_summary(self, business_update: str) -> str:
        """
        Generate an engaging social media post from a business update.

        Args:
            business_update: Raw business update text

        Returns:
            Formatted social media post
        """
        # This is a simplified version - in a real implementation,
        # this would use Claude Code to generate engaging content
        summary = f"Exciting news! 🚀\n\n{business_update}\n\n#BusinessUpdate #Growth #Innovation"
        return summary

    def create_business_summary_report(self, period: str = "weekly") -> str:
        """
        Generate a business summary report from Facebook/Instagram data.

        Args:
            period: Reporting period ('daily', 'weekly', 'monthly')

        Returns:
            Formatted business summary report
        """
        report = f"""
# Facebook/Instagram Business Summary - {period.title()} ({datetime.now().strftime('%Y-%m-%d')})

## Engagement Metrics
- Total Posts: [TO BE IMPLEMENTED]
- Reach: [TO BE IMPLEMENTED]
- Impressions: [TO BE IMPLEMENTED]
- Engagement Rate: [TO BE IMPLEMENTED]

## Top Performing Posts
1. [TO BE IMPLEMENTED]
2. [TO BE IMPLEMENTED]
3. [TO BE IMPLEMENTED]

## Key Insights
- Audience demographics: [TO BE IMPLEMENTED]
- Best posting times: [TO BE IMPLEMENTED]
- Content themes that resonate: [TO BE IMPLEMENTED]

## Recommendations
- Content strategy adjustments: [TO BE IMPLEMENTED]
- Posting schedule optimization: [TO BE IMPLEMENTED]
- Ad spend allocation: [TO BE IMPLEMENTED]

Generated by AI Employee Facebook/Instagram Integration
        """
        return report.strip()


def main():
    """
    Main function for testing the Facebook/Instagram integration.
    """
    # Initialize the integration
    fb_ig = FacebookInstagramIntegration()

    print("Facebook/Instagram Integration Module")
    print("=====================================")
    print("Running in REAL MODE")
    print()

    # Verify credentials
    if fb_ig.access_token:
        print("[SUCCESS] Facebook access token loaded")
        print(f"  Token: {'*' * 20}...{fb_ig.access_token[-10:]}")

        # Test connection by getting page info
        page_id = os.getenv("FACEBOOK_PAGE_ID")
        if page_id:
            try:
                page_info = fb_ig.get_page_info(page_id)
                print(f"[SUCCESS] Connected to Facebook Page: {page_info.get('name', 'Unknown')}")
                print(f"  Page ID: {page_id}")
                print(f"  Category: {page_info.get('category', 'N/A')}")
                print(f"  Fans: {page_info.get('fan_count', 'N/A')}")
            except Exception as e:
                print(f"[FAILED] Error connecting to Facebook: {str(e)}")
        else:
            print("[WARNING] FACEBOOK_PAGE_ID not set in .env")
    else:
        print("[WARNING] Facebook access token not configured")
        print("  Set FACEBOOK_ACCESS_TOKEN in .env file")

    print()
    print("Integration ready for real API operations:")
    print("  - Post to Facebook pages")
    print("  - Post to Instagram Business accounts")
    print("  - Upload photos")
    print("  - Get insights and analytics")


if __name__ == "__main__":
    main()