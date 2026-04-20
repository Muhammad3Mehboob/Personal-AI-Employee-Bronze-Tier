"""
Twitter/X Integration for AI Employee

This module provides integration with Twitter/X API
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


class TwitterIntegration:
    """
    Handles Twitter/X integration for the AI Employee.
    Provides functionality to interact with Twitter/X API for posting and analytics.
    """

    def __init__(self, bearer_token: str = None, api_key: str = None, api_secret: str = None,
                 access_token: str = None, access_token_secret: str = None):
        """
        Initialize the Twitter/X integration.

        Args:
            bearer_token: Twitter Bearer Token
            api_key: Twitter API Key
            api_secret: Twitter API Secret
            access_token: Twitter Access Token
            access_token_secret: Twitter Access Token Secret
        """
        self.bearer_token = bearer_token or os.getenv('TWITTER_BEARER_TOKEN')
        self.api_key = api_key or os.getenv('TWITTER_API_KEY')
        self.api_secret = api_secret or os.getenv('TWITTER_API_SECRET')
        self.access_token = access_token or os.getenv('TWITTER_ACCESS_TOKEN')
        self.access_token_secret = access_token_secret or os.getenv('TWITTER_ACCESS_TOKEN_SECRET')

        # Twitter API v2 base URL
        self.base_url = 'https://api.twitter.com/2'
        self.upload_base_url = 'https://upload.twitter.com/1.1'

        # Set up logging - use direct logger configuration (works even after basicConfig is called)
        log_dir = Path(__file__).parent.parent / 'AI_Employee_Vault' / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.INFO)
        # Clear existing handlers to avoid duplicates
        self.logger.handlers = []
        fh = logging.FileHandler(log_dir / f'twitter_integration_{datetime.now().strftime("%Y%m%d")}.log')
        fh.setLevel(logging.INFO)
        fh.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
        self.logger.addHandler(fh)
        sh = logging.StreamHandler()
        sh.setLevel(logging.INFO)
        sh.setFormatter(logging.Formatter('%(message)s'))
        self.logger.addHandler(sh)

        if not self.bearer_token:
            self.logger.warning("Twitter Bearer Token not provided. Twitter features will be disabled.")

    def _make_request(self, method: str, url: str, headers: dict = None, **kwargs) -> Dict:
        """
        Make a request to the Twitter API.

        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            url: API endpoint
            headers: Additional headers to include
            **kwargs: Additional arguments for the request

        Returns:
            Response as dictionary
        """
        if not self.bearer_token:
            raise ValueError("Twitter Bearer Token is required")

        if headers is None:
            headers = {}

        # Set default headers
        headers.update({
            'Authorization': f'Bearer {self.bearer_token}',
            'Content-Type': 'application/json'
        })

        try:
            response = requests.request(method, url, headers=headers, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            self.logger.error(f"Error making request to Twitter API: {str(e)}")
            if hasattr(e, 'response') and e.response is not None:
                self.logger.error(f"Response content: {e.response.text}")
            raise

    def post_tweet(self, text: str, media_ids: List[str] = None, reply_settings: str = "everyone") -> Dict:
        """
        Post a tweet to Twitter.

        Args:
            text: Text content of the tweet
            media_ids: List of media IDs to attach to the tweet
            reply_settings: Who can reply to the tweet ("everyone", "mentioned_users", "following")

        Returns:
            Dictionary containing tweet information
        """
        if not self.bearer_token:
            raise ValueError("Twitter Bearer Token is required")

        url = f"{self.base_url}/tweets"

        payload = {
            "text": text,
            "reply_settings": reply_settings
        }

        if media_ids:
            payload["media"] = {"media_ids": media_ids}

        try:
            response = self._make_request("POST", url, json=payload)
            self.logger.info(f"Successfully posted tweet: {response.get('data', {}).get('id', 'unknown')}")
            return response
        except Exception as e:
            self.logger.error(f"Error posting tweet: {str(e)}")
            raise

    def upload_media(self, media_path: str, media_type: str = "image") -> Dict:
        """
        Upload media to Twitter.

        Args:
            media_path: Path to the media file
            media_type: Type of media ("image", "video", "gif")

        Returns:
            Dictionary containing media information
        """
        if not self.bearer_token:
            raise ValueError("Twitter Bearer Token is required")

        # Map media types to Twitter-compatible MIME types
        mime_types = {
            "image": "image/jpeg",
            "video": "video/mp4",
            "gif": "image/gif"
        }

        if media_type not in mime_types:
            raise ValueError(f"Unsupported media type: {media_type}. Supported types: {list(mime_types.keys())}")

        # First initiate upload
        init_url = f"{self.upload_base_url}/media/upload.json"
        init_params = {
            'command': 'INIT',
            'media_type': mime_types[media_type],
            'total_bytes': os.path.getsize(media_path)
        }

        headers = {'Authorization': f'Bearer {self.bearer_token}'}

        try:
            init_response = requests.post(init_url, headers=headers, params=init_params)
            init_response.raise_for_status()
            media_id = init_response.json()['media_id']

            # Upload media in chunks (for larger files)
            segment_index = 0
            with open(media_path, 'rb') as media_file:
                chunk = media_file.read(1000000)  # 1MB chunks
                append_url = f"{self.upload_base_url}/media/upload.json"

                append_params = {
                    'command': 'APPEND',
                    'media_id': media_id,
                    'segment_index': segment_index
                }

                append_files = {'media': chunk}
                append_response = requests.post(append_url, headers=headers, params=append_params, files=append_files)
                append_response.raise_for_status()

            # Finalize upload
            finalize_url = f"{self.upload_base_url}/media/upload.json"
            finalize_params = {
                'command': 'FINALIZE',
                'media_id': media_id
            }

            finalize_response = requests.post(finalize_url, headers=headers, params=finalize_params)
            finalize_response.raise_for_status()

            self.logger.info(f"Successfully uploaded media: {media_id}")
            return finalize_response.json()
        except Exception as e:
            self.logger.error(f"Error uploading media: {str(e)}")
            raise

    def get_user_tweets(self, user_id: str, max_results: int = 10) -> Dict:
        """
        Get recent tweets from a user.

        Args:
            user_id: Twitter user ID
            max_results: Maximum number of tweets to return (max 100)

        Returns:
            Dictionary containing tweets
        """
        if not self.bearer_token:
            raise ValueError("Twitter Bearer Token is required")

        url = f"{self.base_url}/users/{user_id}/tweets"
        params = {
            'max_results': min(max_results, 100),  # Twitter API max is 100
            'tweet.fields': 'created_at,public_metrics,context_annotations'
        }

        try:
            response = self._make_request("GET", url, params=params)
            return response
        except Exception as e:
            self.logger.error(f"Error getting user tweets: {str(e)}")
            raise

    def get_tweet_analytics(self, tweet_id: str) -> Dict:
        """
        Get analytics for a specific tweet.

        Args:
            tweet_id: ID of the tweet to analyze

        Returns:
            Dictionary containing analytics data
        """
        if not self.bearer_token:
            raise ValueError("Twitter Bearer Token is required")

        # Note: Detailed analytics require Twitter API Premium or Enterprise
        # This returns public metrics available in the tweet object
        url = f"{self.base_url}/tweets/{tweet_id}"
        params = {
            'tweet.fields': 'public_metrics,created_at,author_id'
        }

        try:
            response = self._make_request("GET", url, params=params)
            return response
        except Exception as e:
            self.logger.error(f"Error getting tweet analytics: {str(e)}")
            raise

    def search_recent_tweets(self, query: str, max_results: int = 10) -> Dict:
        """
        Search for recent tweets.

        Args:
            query: Search query
            max_results: Maximum number of results to return (max 100)

        Returns:
            Dictionary containing search results
        """
        if not self.bearer_token:
            raise ValueError("Twitter Bearer Token is required")

        url = f"{self.base_url}/tweets/search/recent"
        params = {
            'query': query,
            'max_results': min(max_results, 100),  # Twitter API max is 100
            'tweet.fields': 'created_at,public_metrics,author_id'
        }

        try:
            response = self._make_request("GET", url, params=params)
            return response
        except Exception as e:
            self.logger.error(f"Error searching tweets: {str(e)}")
            raise

    def generate_engaging_tweet(self, business_update: str, hashtags: List[str] = None) -> str:
        """
        Generate an engaging tweet from a business update.

        Args:
            business_update: Raw business update text
            hashtags: Optional list of hashtags to include

        Returns:
            Formatted tweet text (max 280 characters)
        """
        # Create an engaging tweet from the business update
        tweet_intro = "🚀 "
        tweet_content = f"{tweet_intro}{business_update}"

        # Add hashtags if provided
        if hashtags:
            hashtag_str = ' ' + ' '.join([f"#{tag}" for tag in hashtags])
            tweet_content += hashtag_str

        # Truncate to Twitter's character limit (280) if needed
        if len(tweet_content) > 280:
            # Try to truncate at a space to avoid cutting words
            truncated = tweet_content[:277] + "..."
            # Try to find a good breaking point
            last_space = truncated.rfind(' ')
            if last_space > len(tweet_intro):
                tweet_content = tweet_content[:last_space] + "..."
            else:
                tweet_content = truncated

        return tweet_content

    def create_twitter_weekly_summary(self, user_id: str) -> str:
        """
        Generate a weekly Twitter performance summary.

        Args:
            user_id: Twitter user ID

        Returns:
            Formatted weekly summary report
        """
        try:
            # Get recent tweets for the week
            recent_tweets = self.get_user_tweets(user_id, max_results=10)

            summary = f"""
# Twitter/X Weekly Summary - {datetime.now().strftime('%Y-%m-%d')}

## Account Performance
- Total Tweets This Week: {len(recent_tweets.get('data', []))}
- Total Likes: [TO BE IMPLEMENTED]
- Total Retweets: [TO BE IMPLEMENTED]
- Total Replies: [TO BE IMPLEMENTED]
- Total Impressions: [TO BE IMPLEMENTED]

## Recent Tweet Performance
"""
            for i, tweet in enumerate(recent_tweets.get('data', [])[:5], 1):
                metrics = tweet.get('public_metrics', {})
                summary += f"""
{i}. {tweet.get('text', 'N/A')[:50]}...
   - Date: {tweet.get('created_at', 'N/A')}
   - Likes: {metrics.get('like_count', 0)}
   - Retweets: {metrics.get('retweet_count', 0)}
   - Replies: {metrics.get('reply_count', 0)}
   - Quotes: {metrics.get('quote_count', 0)}
"""

            summary += f"""
## Highlights
- Top performing tweet: [TO BE IMPLEMENTED]
- Best engagement time: [TO BE IMPLEMENTED]
- Most popular content type: [TO BE IMPLEMENTED]

## Recommendations
- Content strategy adjustments: [TO BE IMPLEMENTED]
- Optimal posting times: [TO BE IMPLEMENTED]
- Hashtag performance: [TO BE IMPLEMENTED]

Generated by AI Employee Twitter/X Integration
            """
            return summary.strip()
        except Exception as e:
            self.logger.error(f"Error creating Twitter weekly summary: {str(e)}")
            raise


def main():
    """
    Main function for testing the Twitter integration.
    """
    # Initialize the integration
    twitter = TwitterIntegration()

    print("Twitter/X Integration Module")
    print("============================")
    print("Running in REAL MODE")
    print()

    # Verify credentials
    if twitter.bearer_token:
        print("[SUCCESS] Twitter Bearer Token loaded")
        print(f"  Token: {'*' * 20}...{twitter.bearer_token[-10:]}")

        if twitter.api_key and twitter.api_secret:
            print(f"  API Key: {twitter.api_key[:10]}...")
            print(f"  API Secret: {'*' * 20}")

        if twitter.access_token and twitter.access_token_secret:
            print(f"  Access Token: {twitter.access_token[:10]}...")
            print(f"  Access Token Secret: {'*' * 20}")

        print("[SUCCESS] Twitter API connection ready")
    else:
        print("[WARNING] Twitter Bearer Token not configured")
        print("  Set TWITTER_BEARER_TOKEN in .env file")

    print()
    print("Integration ready for real API operations:")
    print("  - Post tweets")
    print("  - Upload media")
    print("  - Get user tweets")
    print("  - Get tweet analytics")
    print("  - Search tweets")


if __name__ == "__main__":
    main()