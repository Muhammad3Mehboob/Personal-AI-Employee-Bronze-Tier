# Instagram Integration Skill

## Description
Enables the AI Employee to interact with Instagram Business accounts for content posting, story creation, and performance analytics.

## Capabilities
- Create photo posts on Instagram Business accounts
- Create carousel posts with multiple images
- Create Instagram stories
- Retrieve recent posts and account insights
- Generate engaging captions from business updates
- Create weekly performance summaries

## Usage Examples
```
- "Create an Instagram post about our new product launch"
- "Generate an engaging caption for our service announcement"
- "Create an Instagram story featuring our latest offer"
- "Get insights for our recent Instagram posts"
- "Create a weekly Instagram performance summary"
- "Post our business update to Instagram with a professional photo"
```

## Parameters
- `ig_user_id`: Instagram Business Account User ID
- `caption`: Caption text for the post/story
- `image_url`: URL of the image to post
- `image_path`: Local path to the image file
- `hashtags`: Optional list of hashtags to include
- `location_id`: Optional Facebook Page location ID to tag
- `limit`: Number of recent posts to retrieve (default 10)

## Integration Details
- Utilizes Facebook Graph API for Instagram Business operations
- Requires Facebook Page connected to Instagram Business Account
- Follows Instagram best practices for engagement
- Implements proper media handling for various formats

## MCP Server
- Name: `instagram`
- Functions: `create_instagram_post`, `create_instagram_carousel`, `create_instagram_story`, `get_recent_instagram_posts`, `get_instagram_post_insights`, `get_account_insights`, `generate_engaging_caption`, `create_weekly_summary`

## Security Considerations
- Access tokens stored securely in environment variables
- Content reviewed before posting (can be configured to require approval)
- Rate limiting applied to prevent API abuse
- Proper authentication required for all operations

## Error Handling
- Graceful degradation when API limits reached
- Fallback to local logging if API unavailable
- Detailed error logging for troubleshooting
- Media validation before upload