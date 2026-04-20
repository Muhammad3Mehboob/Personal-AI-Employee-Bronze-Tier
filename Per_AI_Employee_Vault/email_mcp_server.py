"""
Email MCP Server for AI Employee

Provides an MCP (Model Context Protocol) server for sending emails and performing other email-related actions.
This implements the MCP server functionality as described in the Silver tier requirements.
"""

import json
import logging
from pathlib import Path
import time
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
from typing import Dict, Any, List
from dotenv import load_dotenv
load_dotenv()

# Import secure credentials helper
try:
    from credentials_helper import get_smtp_credentials
except (ImportError, ModuleNotFoundError):
    def get_smtp_credentials():
        """Fallback function when credentials_helper is not available."""
        return None

class EmailMCPService:
    """MCP service for email operations."""

    def __init__(self, vault_path: str, smtp_config: Dict[str, Any] = None):
        self.vault_path = Path(vault_path)
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.done = self.vault_path / 'Done'

        # Set up logging - use direct logger configuration (works even after basicConfig is called)
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)
        # Clear existing handlers to avoid duplicates
        self.logger.handlers = []
        fh = logging.FileHandler(log_dir / f'email_mcp_server_{datetime.now().strftime("%Y%m%d")}.log')
        fh.setLevel(logging.INFO)
        fh.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
        self.logger.addHandler(fh)
        sh = logging.StreamHandler()
        sh.setLevel(logging.INFO)
        sh.setFormatter(logging.Formatter('%(message)s'))
        self.logger.addHandler(sh)

        # Load SMTP config (now that logger is ready)
        self.smtp_config = smtp_config or self._load_smtp_config()

        # Create directories if they don't exist
        self.pending_approval.mkdir(parents=True, exist_ok=True)
        self.done.mkdir(parents=True, exist_ok=True)

    def _load_smtp_config(self) -> Dict[str, Any]:
        """Load SMTP configuration from secure credentials vault."""
        # Try secure credentials manager first
        if get_smtp_credentials:
            try:
                creds = get_smtp_credentials()
                if creds and creds.get('password'):
                    self.logger.info("Loaded SMTP credentials from encrypted vault")
                    return {
                        'server': creds.get('server', 'smtp.gmail.com'),
                        'port': creds.get('port', 587),
                        'username': creds.get('username', ''),
                        'password': creds.get('password', ''),
                        'use_tls': True
                    }
            except Exception as e:
                self.logger.warning(f"Failed to load from secure vault: {e}")
        
        # Fallback to environment variables
        self.logger.warning("Falling back to environment variables for SMTP config")
        return {
            'server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
            'port': int(os.getenv('SMTP_PORT', '587')),
            'username': os.getenv('SMTP_USERNAME', ''),
            'password': os.getenv('SMTP_PASSWORD', ''),
            'use_tls': os.getenv('SMTP_USE_TLS', 'true').lower() == 'true'
        }

    def send_email(self, to: str, subject: str, body: str, from_addr: str = None, attachments: List[str] = None) -> bool:
        """Send an email using SMTP."""
        try:
            # Get from address from config or use default
            from_address = from_addr or self.smtp_config.get('username', 'noreply@example.com')

            # Create message
            msg = MIMEMultipart()
            msg['From'] = from_address
            msg['To'] = to
            msg['Subject'] = subject

            # Add body to email
            msg.attach(MIMEText(body, 'plain'))

            # Add attachments if any
            if attachments:
                for file_path in attachments:
                    self._attach_file(msg, file_path)

            # Create SMTP session
            server = smtplib.SMTP(self.smtp_config['server'], self.smtp_config['port'])

            if self.smtp_config['use_tls']:
                server.starttls()  # Enable encryption

            # Login with credentials
            server.login(self.smtp_config['username'], self.smtp_config['password'])

            # Send email
            text = msg.as_string()
            server.sendmail(from_address, to, text)
            server.quit()

            self.logger.info(f"Email sent successfully to {to}")
            return True

        except Exception as e:
            self.logger.error(f"Failed to send email to {to}: {str(e)}")
            return False

    def _attach_file(self, msg: MIMEMultipart, file_path: str):
        """Attach a file to the email."""
        with open(file_path, "rb") as attachment:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(attachment.read())

        encoders.encode_base64(part)
        part.add_header(
            'Content-Disposition',
            f'attachment; filename= {Path(file_path).name}',
        )
        msg.attach(part)

    def draft_email(self, to: str, subject: str, body: str, approval_required: bool = True) -> str:
        """Draft an email and optionally create approval request."""
        if approval_required:
            # Create an approval request in Pending_Approval folder
            timestamp = int(time.time())
            approval_filename = f'EMAIL_APPROVE_{timestamp}.md'
            approval_file = self.pending_approval / approval_filename

            approval_content = f"""---
type: approval_request
action: send_email
created: {datetime.now().isoformat()}
status: pending
---

# Email Approval Request

## Email Details
- **To:** {to}
- **Subject:** {subject}

## Email Body
{body}

## Action Required
- [ ] Review email content
- [ ] Verify recipient is correct
- [ ] Move to /Approved/ folder to send
- [ ] Move to /Rejected/ folder to discard
"""

            approval_file.write_text(approval_content)
            self.logger.info(f"Email draft created for approval: {approval_filename}")
            return f"Approval request created: {approval_filename}"
        else:
            # Send directly
            success = self.send_email(to, subject, body)
            if success:
                return "Email sent successfully"
            else:
                return "Failed to send email"

    def search_emails(self, criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Search for emails based on criteria (simulated)."""
        # In a real implementation, this would connect to an email provider's API
        # to search through existing emails
        self.logger.info(f"Searching emails with criteria: {criteria}")
        return []

    def mark_as_read(self, email_id: str) -> bool:
        """Mark an email as read (simulated)."""
        # In a real implementation, this would connect to an email provider's API
        self.logger.info(f"Marked email as read: {email_id}")
        return True

    def archive_email(self, email_id: str) -> bool:
        """Archive an email (simulated)."""
        # In a real implementation, this would connect to an email provider's API
        self.logger.info(f"Archived email: {email_id}")
        return True

    def process_approved_emails(self):
        """Process emails that have been approved for sending."""
        approved_folder = self.vault_path / 'Approved'

        if not approved_folder.exists():
            self.logger.info("Approved folder does not exist")
            return

        self.logger.info("Checking for approved emails to send...")

        # Process all markdown files in Approved folder
        for approved_file in approved_folder.glob('*.md'):
            try:
                content = approved_file.read_text(encoding='utf-8')

                # Check if this is an outgoing email draft (EMAIL_APPROVE_*.md)
                if approved_file.name.startswith('EMAIL_APPROVE_'):
                    self._process_outgoing_email_draft(approved_file, content)

                # Check if this is an incoming Gmail message that needs a response
                elif 'GMAIL_' in approved_file.name and 'source: gmail' in content:
                    self._process_gmail_response(approved_file, content)

                else:
                    self.logger.info(f"Skipping non-email file: {approved_file.name}")

            except Exception as e:
                self.logger.error(f"Error processing {approved_file.name}: {e}")

    def _process_outgoing_email_draft(self, file_path: Path, content: str):
        """Process an outgoing email draft that was approved."""
        try:
            # Extract email details from the markdown content
            to_email = self._extract_field(content, 'To:')
            subject = self._extract_field(content, 'Subject:')

            # Extract body (everything after "## Email Body")
            body_start = content.find('## Email Body')
            action_start = content.find('## Action Required')

            if body_start != -1 and action_start != -1:
                body = content[body_start + len('## Email Body'):action_start].strip()
            else:
                body = "No body content found"

            # Send the email
            if to_email and subject:
                success = self.send_email(to_email, subject, body)

                if success:
                    # Move to Done folder
                    done_file = self.done / file_path.name
                    file_path.rename(done_file)
                    self.logger.info(f"[SUCCESS] Sent email to {to_email} and moved to Done")
                else:
                    self.logger.error(f"[FAILED] Failed to send email to {to_email}")
            else:
                self.logger.error(f"Missing email details in {file_path.name}")

        except Exception as e:
            self.logger.error(f"Error processing outgoing email draft: {e}")

    def _process_gmail_response(self, file_path: Path, content: str):
        """Process an incoming Gmail message that needs a response."""
        try:
            # Extract original email details
            from_email = self._extract_field(content, 'From:')
            original_subject = self._extract_field(content, 'Subject:')

            # Extract message content
            msg_start = content.find('## Message Content')
            classification_start = content.find('## Classification')

            if msg_start != -1 and classification_start != -1:
                original_message = content[msg_start + len('## Message Content'):classification_start].strip()
            else:
                original_message = "No message content found"

            # Extract email address from "Name <email@example.com>" format
            if '<' in from_email and '>' in from_email:
                reply_to = from_email.split('<')[1].split('>')[0].strip()
            else:
                reply_to = from_email.strip()

            # Generate response subject
            if original_subject.startswith('Re:'):
                reply_subject = original_subject
            else:
                reply_subject = f"Re: {original_subject}"

            # Generate automatic response body
            reply_body = f"""Hello,

Thank you for your message. I have received your email regarding: "{original_subject}"

Your message:
{original_message}

I will review this and get back to you shortly.

Best regards,
AI Employee System
"""

            # Send the reply
            if reply_to:
                success = self.send_email(reply_to, reply_subject, reply_body)

                if success:
                    # Move to Done folder
                    done_file = self.done / file_path.name
                    file_path.rename(done_file)
                    self.logger.info(f"[SUCCESS] Sent reply to {reply_to} and moved to Done")
                else:
                    self.logger.error(f"[FAILED] Failed to send reply to {reply_to}")
            else:
                self.logger.error(f"Could not extract reply-to address from {file_path.name}")

        except Exception as e:
            self.logger.error(f"Error processing Gmail response: {e}")

    def _extract_field(self, content: str, field_name: str) -> str:
        """Extract a field value from markdown content."""
        for line in content.split('\n'):
            if field_name in line:
                # Extract value after the field name
                parts = line.split(field_name, 1)
                if len(parts) > 1:
                    value = parts[1].strip()
                    # Remove markdown formatting
                    value = value.replace('**', '').strip()
                    return value
        return ""

    def handle_mcp_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle an MCP request for email operations."""
        try:
            method = request.get('method')

            if method == 'send_email':
                params = request.get('params', {})
                result = self.send_email(
                    to=params.get('to'),
                    subject=params.get('subject'),
                    body=params.get('body'),
                    from_addr=params.get('from'),
                    attachments=params.get('attachments', [])
                )
                return {'result': result}

            elif method == 'draft_email':
                params = request.get('params', {})
                result = self.draft_email(
                    to=params.get('to'),
                    subject=params.get('subject'),
                    body=params.get('body'),
                    approval_required=params.get('approval_required', True)
                )
                return {'result': result}

            elif method == 'search_emails':
                params = request.get('params', {})
                result = self.search_emails(params)
                return {'result': result}

            elif method == 'mark_as_read':
                params = request.get('params', {})
                result = self.mark_as_read(params.get('email_id'))
                return {'result': result}

            elif method == 'archive_email':
                params = request.get('params', {})
                result = self.archive_email(params.get('email_id'))
                return {'result': result}

            else:
                return {'error': f'Unknown method: {method}'}

        except Exception as e:
            self.logger.error(f"Error handling MCP request: {str(e)}")
            return {'error': str(e)}

    def run_server(self, port: int = 8808):
        """Run the MCP server."""
        # In a real implementation, this would set up an actual MCP server
        # For now, we'll just log that this functionality exists
        self.logger.info(f"Email MCP Server would run on port {port}")
        self.logger.info("Ready to handle email operations via MCP protocol")


def main():
    """Main function to start the Email MCP Server."""
    # Get vault path from environment variable or use default
    vault_path = os.getenv('VAULT_PATH', './AI_Employee_Vault')

    # Create and start the Email MCP Service
    email_mcp_service = EmailMCPService(vault_path)

    print(f"Email MCP Server initialized...")
    print(f"Vault path: {vault_path}")

    # Example usage
    print("\nExample operations available:")
    print("- Send email: email_mcp_service.send_email(to, subject, body)")
    print("- Draft email: email_mcp_service.draft_email(to, subject, body)")
    print("- Process approved emails: email_mcp_service.process_approved_emails()")

    # Start the server (simulated)
    email_mcp_service.run_server()

    # Continuous monitoring loop
    print("\nStarting continuous email monitoring...")
    print("Checking for approved emails every 30 seconds")
    print("Press Ctrl+C to stop\n")

    try:
        while True:
            # Process any approved emails
            email_mcp_service.process_approved_emails()

            # Wait 30 seconds before checking again
            time.sleep(30)
    except KeyboardInterrupt:
        print("\nStopping Email MCP Server...")
        email_mcp_service.logger.info("Email MCP Server stopped by user")


if __name__ == "__main__":
    main()