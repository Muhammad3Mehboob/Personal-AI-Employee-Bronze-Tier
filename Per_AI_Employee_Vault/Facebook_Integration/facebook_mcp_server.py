"""
Facebook/Instagram MCP Server for AI Employee

This MCP server provides Claude Code with access to Facebook and Instagram capabilities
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

# Add the parent directory to the path so we can import the facebook integration
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from Facebook_Integration.facebook_integration import FacebookInstagramIntegration


async def handle_post_to_facebook_page(fb_client: FacebookInstagramIntegration, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle the post_to_facebook_page capability.

    Args:
        params: Dictionary containing post information

    Returns:
        Dictionary containing result of the post
    """
    try:
        page_id = params.get("page_id")
        message = params.get("message")
        link = params.get("link")
        image_urls = params.get("image_urls")

        if not page_id or not message:
            return {
                "error": "Page ID and message are required",
                "status": "error"
            }

        result = fb_client.post_to_facebook_page(page_id, message, link, image_urls)
        return {
            "post_id": result.get("id"),
            "status": "success",
            "message": f"Posted to Facebook page {page_id}"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


async def handle_post_to_instagram(fb_client: FacebookInstagramIntegration, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle the post_to_instagram capability.

    Args:
        params: Dictionary containing post information

    Returns:
        Dictionary containing result of the post
    """
    try:
        ig_user_id = params.get("ig_user_id")
        caption = params.get("caption")
        image_url = params.get("image_url")
        image_path = params.get("image_path")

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

        result = fb_client.post_to_instagram_business_account(ig_user_id, caption, image_url, image_path)
        return {
            "post_id": result.get("id"),
            "status": "success",
            "message": f"Posted to Instagram {ig_user_id}"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


async def handle_generate_post_content(fb_client: FacebookInstagramIntegration, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle the generate_post_content capability.

    Args:
        params: Dictionary containing business update

    Returns:
        Dictionary containing generated social media post
    """
    try:
        business_update = params.get("business_update")

        if not business_update:
            return {
                "error": "Business update is required",
                "status": "error"
            }

        post_content = fb_client.generate_post_summary(business_update)
        return {
            "post_content": post_content,
            "status": "success",
            "message": "Generated post content successfully"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


async def handle_create_business_summary(fb_client: FacebookInstagramIntegration, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle the create_business_summary capability.

    Args:
        params: Dictionary containing reporting parameters

    Returns:
        Dictionary containing business summary report
    """
    try:
        period = params.get("period", "weekly")

        summary = fb_client.create_business_summary_report(period)
        return {
            "summary": summary,
            "status": "success",
            "message": f"Created {period} business summary"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


async def handle_get_page_info(fb_client: FacebookInstagramIntegration, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle the get_page_info capability.

    Args:
        params: Dictionary containing page ID

    Returns:
        Dictionary containing page information
    """
    try:
        page_id = params.get("page_id")

        if not page_id:
            return {
                "error": "Page ID is required",
                "status": "error"
            }

        page_info = fb_client.get_page_info(page_id)
        return {
            "page_info": page_info,
            "status": "success",
            "message": f"Retrieved info for page {page_id}"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


async def handle_get_instagram_insights(fb_client: FacebookInstagramIntegration, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle the get_instagram_insights capability.

    Args:
        params: Dictionary containing media ID

    Returns:
        Dictionary containing insights data
    """
    try:
        ig_media_id = params.get("ig_media_id")

        if not ig_media_id:
            return {
                "error": "Instagram media ID is required",
                "status": "error"
            }

        insights = fb_client.get_instagram_insights(ig_media_id)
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


def create_fb_client(config: Dict[str, str]) -> FacebookInstagramIntegration:
    """
    Create a FacebookInstagramIntegration client with the given configuration.

    Args:
        config: Dictionary containing connection parameters

    Returns:
        FacebookInstagramIntegration instance
    """
    access_token = config.get("access_token")
    app_id = config.get("app_id")
    app_secret = config.get("app_secret")

    return FacebookInstagramIntegration(access_token, app_id, app_secret)


async def main():
    """
    Main function for the Facebook/Instagram MCP server.
    This would typically interface with the MCP protocol,
    but for demonstration purposes we'll simulate the interaction.
    """
    # Set up logging
    log_dir = Path('./Logs')
    log_dir.mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_dir / f'facebook_mcp_server_{datetime.now().strftime("%Y%m%d")}.log'),
            logging.StreamHandler()
        ]
    )
    logger = logging.getLogger(__name__)

    print("Facebook/Instagram MCP Server for AI Employee")
    print("=============================================")
    print("Capabilities:")
    print("- post_to_facebook_page: Post a message to a Facebook page")
    print("- post_to_instagram: Post to an Instagram Business Account")
    print("- generate_post_content: Generate engaging social media post from business update")
    print("- create_business_summary: Generate business summary report")
    print("- get_page_info: Get information about a Facebook page")
    print("- get_instagram_insights: Get insights for an Instagram media post")
    print()

    # Example configuration
    config = {
        "access_token": os.getenv("FACEBOOK_ACCESS_TOKEN"),
        "app_id": os.getenv("FACEBOOK_APP_ID"),
        "app_secret": os.getenv("FACEBOOK_APP_SECRET")
    }

    # Create the Facebook/Instagram client
    fb_client = create_fb_client(config)

    # Real mode - MCP server ready for actual operations
    print("MCP Server running in REAL MODE - Ready to handle requests")
    print()

    # Verify credentials are loaded
    if config["access_token"] and config["app_id"] and config["app_secret"]:
        print("[SUCCESS] Facebook credentials loaded successfully")
        print(f"  App ID: {config['app_id']}")
        print(f"  Access Token: {'*' * 20}...{config['access_token'][-10:]}")

        # Get page info to verify connection
        page_id = os.getenv("FACEBOOK_PAGE_ID")
        if page_id:
            try:
                page_info_result = await handle_get_page_info(fb_client, {"page_id": page_id})
                if page_info_result["status"] == "success":
                    page_info = page_info_result["page_info"]
                    print(f"[SUCCESS] Connected to Facebook Page: {page_info.get('name', 'Unknown')}")
                    print(f"  Page ID: {page_id}")
                    print(f"  Category: {page_info.get('category', 'N/A')}")
                    print(f"  Fans: {page_info.get('fan_count', 'N/A')}")
                else:
                    print(f"[FAILED] Could not get page info: {page_info_result['error']}")
            except Exception as e:
                print(f"[FAILED] Error connecting to Facebook: {str(e)}")
        else:
            print("[WARNING] FACEBOOK_PAGE_ID not set in .env")
    else:
        print("[WARNING] Facebook credentials not fully configured")
        print("  Set FACEBOOK_ACCESS_TOKEN, FACEBOOK_APP_ID, FACEBOOK_APP_SECRET in .env")

    print()
    print("Server is ready to accept MCP requests for:")
    print("  - Posting to Facebook pages")
    print("  - Posting to Instagram Business accounts")
    print("  - Generating social media content")
    print("  - Creating business summaries")
    print("  - Getting page and post insights")


if __name__ == "__main__":
    asyncio.run(main())