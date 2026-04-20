# Facebook/Instagram Integration Skill

## Description
Enables the AI Employee to interact with Facebook and Instagram platforms for business promotion, customer engagement, and social media management.

## Capabilities
- Post content to Facebook pages
- Post content to Instagram Business accounts
- Generate engaging social media content from business updates
- Retrieve page and post insights
- Create business summary reports from social media metrics

## Usage Examples
```
- "Create a Facebook post about our new product launch"
- "Generate an Instagram post for our latest service offering"
- "Create a social media summary report for this month"
- "Post our weekly business update to Facebook and Instagram"
```

## Parameters
- `content`: The business update or message to transform into social media content
- `platform`: Target platform (facebook, instagram, or both)
- `hashtags`: Optional hashtags to include
- `call_to_action`: Optional call to action to include

## Integration Details
- Utilizes Facebook Graph API for Facebook operations
- Uses Instagram Business API for Instagram operations
- Requires proper authentication tokens
- Follows social media best practices for engagement

## MCP Server
- Name: `facebook`
- Functions: `post_to_facebook_page`, `post_to_instagram`, `generate_post_content`, `create_business_summary`

## Security Considerations
- Tokens stored securely in environment variables
- Content reviewed before posting (can be configured to require approval)
- Rate limiting applied to prevent API abuse

## Error Handling
- Graceful degradation when API limits reached
- Fallback to local logging if API unavailable
- Detailed error logging for troubleshooting