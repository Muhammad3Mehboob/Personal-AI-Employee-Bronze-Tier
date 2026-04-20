# LinkedIn Poster Skill

## Description
Automatically posts on LinkedIn about business updates to generate sales. Part of the Silver tier requirement for LinkedIn integration.

## Requirements
- LinkedIn API credentials
- Internet connectivity
- Post content guidelines compliance

## Configuration
```yaml
name: linkedin-poster
type: action
triggers:
  - business_update_occurred
  - marketing_opportunity_detected
schedule: "0 9,13,16 * * *"  # At 9 AM, 1 PM, 4 PM on weekdays
```

## Inputs
- `post_content`: Content to post on LinkedIn
- `hashtags`: Hashtags to include in the post
- `image_path`: Optional image to attach to the post
- `post_schedule`: Timing for when to post

## Functionality
1. Formats business updates into engaging LinkedIn posts
2. Applies relevant hashtags for better reach
3. Schedules posts for optimal engagement times
4. Tracks post performance metrics
5. Creates approval request for sensitive business posts

## Post Types Supported
- Business updates
- Sales announcements
- Industry insights
- Success stories
- Professional achievements

## Approval Workflow
Posts containing sensitive information are routed to Pending_Approval folder for human review before publishing.

## Output
- Updates to Dashboard.md with post metrics
- Approval requests in Pending_Approval folder for sensitive content
- Post scheduling confirmation in Done folder