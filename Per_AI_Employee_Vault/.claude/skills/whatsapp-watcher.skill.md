# WhatsApp Watcher Skill

## Description
Monitors WhatsApp for new messages and creates action items when important messages are received. Part of the Silver tier requirement for multiple watcher scripts.

## Requirements
- WhatsApp Business API credentials OR WhatsApp Web automation
- Internet connectivity
- Playwright for web automation (if using WhatsApp Web)

## Configuration
```yaml
name: whatsapp-watcher
type: watcher
triggers:
  - new_whatsapp_message
  - message_keyword_match
schedule: "*/1 * * * *"  # Every minute for real-time monitoring
```

## Inputs
- `session_path`: Path to WhatsApp session data
- `keywords`: Keywords to monitor for priority messages
- `contact_whitelist`: List of approved contacts to monitor
- `message_types`: Types of messages to monitor (text, media, etc.)

## Functionality
1. Monitors WhatsApp for new messages using API or web automation
2. Identifies priority messages based on keywords
3. Creates action items in Needs_Action folder for important messages
4. Routes urgent messages to immediate attention workflows
5. Updates Inbox folder with received messages

## Keyword Monitoring
- **Urgent**: urgent, asap, immediately, help, emergency
- **Business**: order, payment, invoice, delivery, business, sale
- **Personal**: personal messages from whitelisted contacts

## Priority Classification
- **High**: Messages containing urgent keywords or from VIP contacts
- **Medium**: Business-related messages
- **Low**: General personal messages

## Security Considerations
- Only monitors messages from whitelisted contacts
- Respects privacy by not storing message content longer than necessary
- Follows WhatsApp Terms of Service

## Output
Creates markdown files in Needs_Action with message details and suggested actions. Messages requiring human response are flagged for approval workflow.