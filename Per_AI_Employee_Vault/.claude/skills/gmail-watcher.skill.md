# Gmail Watcher Skill

## Description
Monitors Gmail for new messages and creates action items when important emails are received. Part of the Silver tier requirement for multiple watcher scripts.

## Requirements
- Gmail API credentials
- Internet connectivity
- Proper OAuth setup

## Configuration
```yaml
name: gmail-watcher
type: watcher
triggers:
  - new_email_received
  - email_priority_change
schedule: "*/2 * * * *"  # Every 2 minutes
```

## Inputs
- `credentials_path`: Path to Gmail API credentials file
- `check_interval`: How often to check for new emails (seconds)
- `priority_keywords`: Keywords that indicate high priority emails

## Functionality
1. Connects to Gmail API using OAuth
2. Checks for unread emails periodically
3. Classifies emails by priority based on subject/content
4. Creates action items in Needs_Action folder for important emails
5. Updates Inbox folder with received emails

## Priority Classification
- **High**: Urgent, ASAP, emergency, payment, invoice, deadline
- **Medium**: Important, follow-up, meeting, business
- **Low**: General correspondence

## Output
Creates markdown files in Needs_Action with email details and suggested actions.