# Twitter/X Integration Skill

## Description
Enables the AI Employee to interact with Twitter/X platform for content posting, engagement, and performance analytics.

## Capabilities
- Post tweets to Twitter/X accounts
- Upload media (images, videos) to tweets
- Retrieve recent tweets from user accounts
- Get analytics for specific tweets
- Search for recent tweets by topic
- Generate engaging tweets from business updates
- Create weekly performance summaries

## Usage Examples
```
- "Post a tweet about our new product launch"
- "Upload a product image and include it in a tweet"
- "Get analytics for our recent tweet about the webinar"
- "Search for tweets about our brand mentions"
- "Generate an engaging tweet from our business update"
- "Create a weekly Twitter performance summary"
- "Tweet our business update with relevant hashtags"
```

## Parameters
- `text`: Text content of the tweet
- `media_ids`: List of media IDs to attach to the tweet
- `reply_settings`: Who can reply to the tweet ("everyone", "mentioned_users", "following")
- `media_path`: Local path to media file for upload
- `media_type`: Type of media ("image", "video", "gif")
- `user_id`: Twitter user ID for retrieving tweets
- `tweet_id`: ID of specific tweet for analytics
- `query`: Search query for finding tweets
- `max_results`: Maximum number of results to return
- `business_update`: Raw business update text for generating tweets
- `hashtags`: Optional list of hashtags to include

## Integration Details
- Utilizes Twitter API v2 for posting and analytics
- Follows Twitter best practices for engagement
- Implements proper media handling for various formats
- Respects Twitter's character limits (280 characters)

## MCP Server
- Name: `twitter`
- Functions: `post_tweet`, `upload_media`, `get_user_tweets`, `get_tweet_analytics`, `search_tweets`, `generate_tweet_content`, `create_weekly_summary`

## Security Considerations
- API credentials stored securely in environment variables
- Content reviewed before posting (can be configured to require approval)
- Rate limiting applied to prevent API abuse
- Proper authentication required for all operations

## Error Handling
- Graceful degradation when API limits reached
- Fallback to local logging if API unavailable
- Detailed error logging for troubleshooting
- Character limit validation before posting