# Email MCP Server Skill

## Description
Provides an MCP (Model Context Protocol) server for sending emails and performing other email-related actions. Part of the Silver tier requirement for MCP server integration.

## Requirements
- Email SMTP credentials
- Network connectivity
- Claude Code MCP support

## Configuration
```yaml
name: email-mcp-server
type: mcp-server
capabilities:
  - send_email
  - draft_email
  - search_emails
  - mark_read
  - archive_email
```

## Inputs
- `smtp_config`: SMTP server configuration
- `credentials`: Email account credentials
- `rate_limits`: Rate limiting configuration for API calls

## Functionality
1. Provides MCP interface for email operations
2. Sends emails based on action items from orchestrator
3. Drafts emails for approval workflow
4. Searches emails for information retrieval
5. Marks emails as read after processing
6. Archives processed emails

## MCP Capabilities
- **send_email**: Send emails to specified recipients
- **draft_email**: Create email drafts for approval
- **search_emails**: Search for specific emails by criteria
- **mark_read**: Mark emails as read after processing
- **archive_email**: Move emails to archive after processing

## Security Features
- Secure credential handling
- Rate limiting to prevent spam
- Approval workflow for sensitive emails
- Audit logging for all email operations

## Integration Points
- Reads from Pending_Approval folder for approved emails to send
- Updates Dashboard.md with email status
- Creates action items in Needs_Action for failed operations

## Error Handling
- Retry mechanism for failed email sends
- Notification system for permanent failures
- Fallback to manual processing when needed