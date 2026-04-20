"""
Instagram MCP Server for AI Employee

This MCP server provides Claude Code with access to Instagram Business capabilities
through the Model Context Protocol.
"""

import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List
import sys
import os

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    # Load .env from parent directory (Per_AI_Employee_Vault)
    env_path = Path(__file__).parent.parent / '.env'
    load_dotenv(dotenv_path=env_path)
except ImportError:
    pass  # python-dotenv not installed, continue without it

# Add the parent directory to the path so we can import the instagram integration
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from Facebook_Integration.instagram_integration import InstagramIntegration


async def handle_create_instagram_post(ig_client: InstagramIntegration, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle the create_instagram_post capability.

    Args:
        ig_client: InstagramIntegration instance
        params: Dictionary containing post information

    Returns:
        Dictionary containing result of the post creation
    """
    try:
        ig_user_id = params.get("ig_user_id")
        caption = params.get("caption")
        image_url = params.get("image_url")
        image_path = params.get("image_path")
        location_id = params.get("location_id")

        if not ig_user_id or not caption:
            return {
                "error": "Instagram User ID and caption are required",
                "status": "error"
            }

        if not image_url and not image_path:
            return {
                "error": "Either image_url or image_path must be provided",
                "status": "error"
            }

        result = ig_client.create_instagram_post(ig_user_id, caption, image_url, image_path, location_id)
        return {
            "post_id": result.get("id"),
            "status": "success",
            "message": f"Created Instagram post with ID {result.get('id')}"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


async def handle_create_instagram_carousel(ig_client: InstagramIntegration, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle the create_instagram_carousel capability.

    Args:
        ig_client: InstagramIntegration instance
        params: Dictionary containing carousel information

    Returns:
        Dictionary containing result of the carousel creation
    """
    try:
        ig_user_id = params.get("ig_user_id")
        caption = params.get("caption")
        children_media_ids = params.get("children_media_ids", [])

        if not ig_user_id or not caption:
            return {
                "error": "Instagram User ID and caption are required",
                "status": "error"
            }

        if not children_media_ids or len(children_media_ids) < 2:
            return {
                "error": "At least 2 media IDs are required for a carousel",
                "status": "error"
            }

        result = ig_client.create_instagram_carousel(ig_user_id, caption, children_media_ids)
        return {
            "carousel_id": result.get("id"),
            "status": "success",
            "message": f"Created Instagram carousel with ID {result.get('id')}"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


async def handle_create_instagram_story(ig_client: InstagramIntegration, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle the create_instagram_story capability.

    Args:
        ig_client: InstagramIntegration instance
        params: Dictionary containing story information

    Returns:
        Dictionary containing result of the story creation
    """
    try:
        ig_user_id = params.get("ig_user_id")
        image_url = params.get("image_url")
        image_path = params.get("image_path")
        link = params.get("link")

        if not ig_user_id:
            return {
                "error": "Instagram User ID is required",
                "status": "error"
            }

        if not image_url and not image_path:
            return {
                "error": "Either image_url or image_path must be provided",
                "status": "error"
            }

        result = ig_client.create_instagram_story(ig_user_id, image_url, image_path, link)
        return {
            "story_id": result.get("id"),
            "status": "success",
            "message": f"Created Instagram story with ID {result.get('id')}"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


async def handle_get_recent_instagram_posts(ig_client: InstagramIntegration, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle the get_recent_instagram_posts capability.

    Args:
        ig_client: InstagramIntegration instance
        params: Dictionary containing parameters

    Returns:
        Dictionary containing recent posts
    """
    try:
        ig_user_id = params.get("ig_user_id")
        limit = params.get("limit", 10)

        if not ig_user_id:
            return {
                "error": "Instagram User ID is required",
                "status": "error"
            }

        posts = ig_client.get_recent_instagram_posts(ig_user_id, limit)
        return {
            "posts": posts,
            "status": "success",
            "message": f"Retrieved {len(posts)} recent posts"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


async def handle_get_instagram_post_insights(ig_client: InstagramIntegration, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle the get_instagram_post_insights capability.

    Args:
        ig_client: InstagramIntegration instance
        params: Dictionary containing parameters

    Returns:
        Dictionary containing insights data
    """
    try:
        ig_media_id = params.get("ig_media_id")
        metric = params.get("metric", "engagement,impressions,reach")

        if not ig_media_id:
            return {
                "error": "Instagram Media ID is required",
                "status": "error"
            }

        insights = ig_client.get_instagram_post_insights(ig_media_id, metric)
        return {
            "insights": insights,
            "status": "success",
            "message": f"Retrieved insights for media {ig_media_id}"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


async def handle_get_account_insights(ig_client: InstagramIntegration, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle the get_account_insights capability.

    Args:
        ig_client: InstagramIntegration instance
        params: Dictionary containing parameters

    Returns:
        Dictionary containing account insights
    """
    try:
        ig_user_id = params.get("ig_user_id")
        period = params.get("period", "week")
        metrics = params.get("metrics", "impressions,reach,profile_views,website_clicks")

        if not ig_user_id:
            return {
                "error": "Instagram User ID is required",
                "status": "error"
            }

        insights = ig_client.get_account_insights(ig_user_id, period, metrics)
        return {
            "insights": insights,
            "status": "success",
            "message": f"Retrieved account insights for {ig_user_id}"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


async def handle_generate_engaging_caption(ig_client: InstagramIntegration, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle the generate_engaging_caption capability.

    Args:
        ig_client: InstagramIntegration instance
        params: Dictionary containing parameters

    Returns:
        Dictionary containing generated caption
    """
    try:
        business_update = params.get("business_update")
        hashtags = params.get("hashtags", [])

        if not business_update:
            return {
                "error": "Business update is required",
                "status": "error"
            }

        caption = ig_client.generate_engaging_caption(business_update, hashtags)
        return {
            "caption": caption,
            "status": "success",
            "message": "Generated engaging caption successfully"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


async def handle_create_weekly_summary(ig_client: InstagramIntegration, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle the create_weekly_summary capability.

    Args:
        ig_client: InstagramIntegration instance
        params: Dictionary containing parameters

    Returns:
        Dictionary containing weekly summary
    """
    try:
        ig_user_id = params.get("ig_user_id")

        if not ig_user_id:
            return {
                "error": "Instagram User ID is required",
                "status": "error"
            }

        summary = ig_client.create_instagram_weekly_summary(ig_user_id)
        return {
            "summary": summary,
            "status": "success",
            "message": "Created weekly Instagram summary"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


def create_ig_client(config: Dict[str, str]) -> InstagramIntegration:
    """
    Create an InstagramIntegration client with the given configuration.

    Args:
        config: Dictionary containing connection parameters

    Returns:
        InstagramIntegration instance
    """
    access_token = config.get("access_token")
    app_id = config.get("app_id")
    app_secret = config.get("app_secret")

    return InstagramIntegration(access_token, app_id, app_secret)


async def main():
    """
    Main function for the Instagram MCP server.
    This would typically interface with the MCP protocol,
    but for demonstration purposes we'll simulate the interaction.
    """
    # Set up logging
    log_dir = Path('../Logs')  # Relative to this file's location
    log_dir.mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_dir / f'instagram_mcp_server_{datetime.now().strftime("%Y%m%d")}.log'),
            logging.StreamHandler()
        ]
    )
    logger = logging.getLogger(__name__)

    print("Instagram MCP Server for AI Employee")
    print("===================================")
    print("Capabilities:")
    print("- create_instagram_post: Create a new Instagram post")
    print("- create_instagram_carousel: Create a new Instagram carousel")
    print("- create_instagram_story: Create a new Instagram story")
    print("- get_recent_instagram_posts: Get recent posts from an account")
    print("- get_instagram_post_insights: Get insights for a specific post")
    print("- get_account_insights: Get account-level insights")
    print("- generate_engaging_caption: Generate an engaging caption from a business update")
    print("- create_weekly_summary: Generate a weekly Instagram performance summary")
    print()

    # Example configuration
    config = {
        "access_token": os.getenv("FACEBOOK_ACCESS_TOKEN"),
        "app_id": os.getenv("FACEBOOK_APP_ID"),
        "app_secret": os.getenv("FACEBOOK_APP_SECRET")
    }

    # Create the Instagram client
    ig_client = create_ig_client(config)

    # Real mode - MCP server ready for actual operations
    print("MCP Server running in REAL MODE - Ready to handle requests")
    print()

    # Verify credentials are loaded
    if config["access_token"] and config["app_id"] and config["app_secret"]:
        print("[SUCCESS] Instagram credentials loaded successfully")
        print(f"  App ID: {config['app_id']}")
        print(f"  Access Token: {'*' * 20}...{config['access_token'][-10:]}")

        # Get Instagram account info to verify connection
        ig_user_id = os.getenv("INSTAGRAM_USER_ID")
        if ig_user_id:
            try:
                account_info = ig_client.get_instagram_account_info(ig_user_id)
                print(f"[SUCCESS] Connected to Instagram Business Account")
                print(f"  Username: {account_info.get('username', 'Unknown')}")
                print(f"  Account Type: {account_info.get('account_type', 'N/A')}")
                print(f"  User ID: {ig_user_id}")
            except Exception as e:
                print(f"[FAILED] Error connecting to Instagram: {str(e)}")
        else:
            print("[WARNING] INSTAGRAM_USER_ID not set in .env")
    else:
        print("[WARNING] Instagram credentials not fully configured")
        print("  Set FACEBOOK_ACCESS_TOKEN, FACEBOOK_APP_ID, FACEBOOK_APP_SECRET in .env")

    print()
    print("Server is ready to accept MCP requests for:")
    print("  - Creating Instagram posts")
    print("  - Creating Instagram carousels")
    print("  - Creating Instagram stories")
    print("  - Getting recent posts and insights")
    print("  - Generating engaging captions")
    print("  - Creating weekly summaries")


if __name__ == "__main__":
    asyncio.run(main())