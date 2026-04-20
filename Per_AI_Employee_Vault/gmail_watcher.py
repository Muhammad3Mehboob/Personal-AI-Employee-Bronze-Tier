"""
Gmail Watcher for AI Employee - With Authentication

Monitors Gmail for new messages and creates action items when important emails are received.
This implements the Gmail watcher as described in the Silver tier requirements.
"""

import time
import logging
from pathlib import Path
from datetime import datetime
import os
import pickle
import base64
from typing import List, Dict, Any

try:
    from google.auth.transport.requests import Request
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    GOOGLE_AVAILABLE = True
    SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
except ImportError:
    GOOGLE_AVAILABLE = False
    print("WARNING: Google API libraries not installed. Run: pip install google-api-python-client google-auth-oauthlib google-auth-httplib2")

class GmailWatcher:
    """Watches Gmail for new important messages."""

    def __init__(self, vault_path: str, credentials_path: str = None):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.inbox = self.vault_path / 'Inbox'
        self.credentials_path = Path(credentials_path or os.getenv('GMAIL_CREDENTIALS_PATH', './gmail_credentials.json'))
        self.token_path = self.vault_path / 'gmail_token.pickle'
        self.processed_ids = set()

        # Define keywords for priority detection
        self.high_priority_keywords = [
            'urgent', 'asap', 'immediately', 'critical', 'emergency',
            'payment', 'invoice', 'bill', 'due', 'deadline', 'meeting'
        ]
        self.medium_priority_keywords = [
            'important', 'follow', 'up', 'remind', 'schedule', 'appointment',
            'business', 'proposal', 'contract', 'agreement'
        ]

        # Create directories if they don't exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.inbox.mkdir(parents=True, exist_ok=True)

        # Set up logging - use direct logger configuration (works even after basicConfig is called)
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)
        # Clear existing handlers to avoid duplicates
        self.logger.handlers = []
        fh = logging.FileHandler(log_dir / f'gmail_watcher_{datetime.now().strftime("%Y%m%d")}.log')
        fh.setLevel(logging.INFO)
        fh.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
        self.logger.addHandler(fh)
        sh = logging.StreamHandler()
        sh.setLevel(logging.INFO)
        sh.setFormatter(logging.Formatter('%(message)s'))
        self.logger.addHandler(sh)

        # Initialize Gmail service
        self.service = self._initialize_gmail_service()

    def _initialize_gmail_service(self):
        """Initialize Gmail API service with authentication."""
        if not GOOGLE_AVAILABLE:
            self.logger.warning("Google API libraries not available. Gmail watcher disabled.")
            return None

        creds = None

        # Load existing token if available
        if self.token_path.exists():
            try:
                with open(self.token_path, 'rb') as token:
                    creds = pickle.load(token)
            except Exception as e:
                self.logger.warning(f"Could not load token file: {e}")

        # If no valid credentials, request authorization
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    self.logger.warning(f"Token refresh failed: {e}")
                    # Delete the expired token file to force re-authentication
                    if self.token_path.exists():
                        self.token_path.unlink()
                    creds = None

            if not creds:
                if not self.credentials_path.exists():
                    self.logger.error(f"Gmail credentials file not found at {self.credentials_path}")
                    self.logger.info("Please set up Gmail credentials first.")
                    return None

                try:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(self.credentials_path), SCOPES
                    )
                    creds = flow.run_local_server(port=0)
                except Exception as e:
                    self.logger.error(f"Authentication failed: {e}")
                    return None

            # Save credentials for next run
            with open(self.token_path, 'wb') as token:
                pickle.dump(creds, token)

        # Build the Gmail service
        try:
            service = build('gmail', 'v1', credentials=creds)
            self.logger.info("Gmail service initialized successfully")
            return service
        except Exception as e:
            self.logger.error(f"Failed to build Gmail service: {e}")
            return None

    def check_for_updates(self) -> List[Dict]:
        """Check Gmail for new important messages."""
        if not self.service:
            self.logger.info("Gmail service not available, skipping check")
            return []

        try:
            # Get messages from last 1 hour
            from datetime import datetime, timedelta, timezone

            # Calculate one hour ago
            one_hour_ago = datetime.now(timezone.utc) - timedelta(hours=1)
            # Format for Gmail query (Gmail expects YYYY/MM/DD format)
            date_str = one_hour_ago.strftime('%Y/%m/%d')

            results = self.service.users().messages().list(
                userId='me',
                q=f'is:unread after:{date_str}',
                maxResults=10
            ).execute()

            messages = results.get('messages', [])

            if not messages:
                self.logger.info("No new unread messages")
                return []

            # Get full message details
            detailed_messages = []
            for msg in messages:
                if msg['id'] not in self.processed_ids:
                    try:
                        full_message = self.service.users().messages().get(
                            userId='me', id=msg['id']
                        ).execute()

                        processed_msg = self._process_message(full_message)
                        detailed_messages.append(processed_msg)
                        self.processed_ids.add(msg['id'])
                    except Exception as e:
                        self.logger.error(f"Error processing message {msg['id']}: {e}")

            self.logger.info(f"Found {len(detailed_messages)} new messages to process")
            return detailed_messages

        except Exception as e:
            self.logger.error(f"Error checking for Gmail updates: {e}")
            return []

    def _process_message(self, message: Dict) -> Dict:
        """Extract relevant information from a Gmail message."""
        # Extract headers
        headers = {h['name'].lower(): h['value'] for h in message['payload'].get('headers', [])}

        # Extract message body
        body = self._extract_body(message)

        return {
            'id': message['id'],
            'threadId': message.get('threadId'),
            'from': headers.get('from', 'Unknown Sender'),
            'subject': headers.get('subject', 'No Subject'),
            'date': headers.get('date', ''),
            'snippet': message.get('snippet', ''),
            'body': body,
            'labels': message.get('labelIds', []),
            'sizeEstimate': message.get('sizeEstimate', 0)
        }

    def _extract_body(self, message: Dict) -> str:
        """Extract body text from a Gmail message."""
        body = ""

        # Handle different message payload structures
        if 'parts' in message['payload']:
            for part in message['payload']['parts']:
                if part['mimeType'] == 'text/plain':
                    if 'data' in part['body']:
                        body_data = part['body']['data']
                        body = base64.urlsafe_b64decode(body_data).decode('utf-8')
                        break
        else:
            # Simple message structure
            if 'body' in message['payload'] and 'data' in message['payload']['body']:
                body_data = message['payload']['body']['data']
                body = base64.urlsafe_b64decode(body_data).decode('utf-8')

        return body

    def create_action_file(self, message: Dict) -> Path:
        """Create an action file for an important Gmail message."""
        # Generate unique filename based on message ID and timestamp
        message_id = message.get('id', 'unknown')
        timestamp = int(time.time())

        action_filename = f'GMAIL_IMPORTANT_{message_id}_{timestamp}.md'
        action_file = self.needs_action / action_filename

        # Extract message details
        sender = message.get('from', 'Unknown Sender')
        subject = message.get('subject', 'No Subject')
        snippet = message.get('snippet', 'No content available')
        body = message.get('body', '')
        date = message.get('date', datetime.now().isoformat())

        # Determine priority based on keywords in subject/content
        priority = self._determine_priority(subject, body)
        category = self._classify_message(subject, body)

        # Create action content
        content = f"""---
type: email
from: {sender}
subject: {subject}
received: {date}
priority: {priority}
category: {category}
status: pending
source: gmail
---

# New Gmail Message

## Email Details
- **From:** {sender}
- **Subject:** {subject}
- **Received:** {date}
- **Priority:** {priority}
- **Category:** {category}

## Message Content
{body if body else snippet}

## Classification
- **Priority:** {priority}
- **Category:** {category}

## Suggested Actions
- [ ] Review full message
- [ ] Respond if necessary
- [ ] Flag for follow-up if needed
- [ ] Archive after processing

## Next Steps
Process according to Company Handbook rules for email handling.
"""

        action_file.write_text(content, encoding='utf-8')

        # Also create an entry in Inbox
        inbox_filename = f'GMAIL_INBOX_{message_id}_{timestamp}.md'
        inbox_file = self.inbox / inbox_filename
        inbox_file.write_text(content.replace('Needs_Action', 'Inbox'), encoding='utf-8')

        self.logger.info(f"Created Gmail action file: {action_filename}")

        return action_file

    def _determine_priority(self, subject: str, content: str) -> str:
        """Determine priority level based on keywords."""
        subject_lower = subject.lower()
        content_lower = content.lower()

        # Check for high priority
        for keyword in self.high_priority_keywords:
            if keyword in subject_lower or keyword in content_lower:
                return 'high'

        # Check for medium priority
        for keyword in self.medium_priority_keywords:
            if keyword in subject_lower or keyword in content_lower:
                return 'medium'

        return 'low'

    def _classify_message(self, subject: str, content: str) -> str:
        """Classify message type based on content."""
        subject_lower = subject.lower()
        content_lower = content.lower()

        if any(word in subject_lower or word in content_lower for word in ['payment', 'invoice', 'bill', 'money', 'finance']):
            return 'financial'
        elif any(word in subject_lower or word in content_lower for word in ['meeting', 'schedule', 'appointment', 'calendar']):
            return 'scheduling'
        elif any(word in subject_lower or word in content_lower for word in ['business', 'sale', 'customer', 'client']):
            return 'business'
        elif any(word in subject_lower or word in content_lower for word in ['social', 'linkedin', 'facebook', 'twitter']):
            return 'social_media'
        elif any(word in subject_lower or word in content_lower for word in ['urgent', 'asap', 'immediately', 'emergency']):
            return 'urgent'
        else:
            return 'general'

    def run(self, check_interval: int = 120):  # Check every 2 minutes
        """Main run loop for the Gmail watcher."""
        self.logger.info(f'Starting Gmail Watcher (checking every {check_interval}s)')
        if not self.service:
            self.logger.warning("Gmail service not initialized. Check credentials and authentication.")
            return

        while True:
            try:
                items = self.check_for_updates()
                for item in items:
                    self.create_action_file(item)
            except Exception as e:
                self.logger.error(f'Error in Gmail Watcher: {e}')

            time.sleep(check_interval)


def main():
    """Main function to start the Gmail watcher."""
    # Get vault path from environment variable or use default
    vault_path = os.getenv('VAULT_PATH', './AI_Employee_Vault')
    credentials_path = os.getenv('GMAIL_CREDENTIALS_PATH', './gmail_credentials.json')

    # Create and start the Gmail watcher
    gmail_watcher = GmailWatcher(vault_path, credentials_path)

    print(f"Starting Gmail Watcher...")
    print(f"Vault path: {vault_path}")
    print(f"Credentials path: {credentials_path}")

    if not gmail_watcher.service:
        print("WARNING: Gmail service not initialized. Please check credentials and authentication.")
        print("INFO: Run this script again after setting up proper credentials.")

    print("Press Ctrl+C to stop")

    try:
        gmail_watcher.run()
    except KeyboardInterrupt:
        print("\nStopping Gmail Watcher...")


if __name__ == "__main__":
    main()