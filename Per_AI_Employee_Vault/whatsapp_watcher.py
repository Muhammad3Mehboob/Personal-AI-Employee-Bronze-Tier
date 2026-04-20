"""
WhatsApp Watcher for AI Employee

Monitors WhatsApp for new messages using Playwright-based WhatsApp Web automation
and creates action items when important messages are received.
This implements the WhatsApp watcher as described in the Silver tier requirements.
"""

import time
import logging
from pathlib import Path
from datetime import datetime
import os
from typing import List, Dict, Any
from abc import ABC, abstractmethod

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # If python-dotenv is not installed, continue without loading .env
    pass

class BaseWatcher(ABC):
    """Base class for all watchers as specified in the hackathon document."""

    def __init__(self, vault_path: str, check_interval: int = 60):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.check_interval = check_interval
        self.logger = logging.getLogger(self.__class__.__name__)

    @abstractmethod
    def check_for_updates(self) -> list:
        """Return list of new items to process"""
        pass

    @abstractmethod
    def create_action_file(self, item) -> Path:
        """Create .md file in Needs_Action folder"""
        pass

    def run(self):
        self.logger.info(f'Starting {self.__class__.__name__}')
        while True:
            try:
                items = self.check_for_updates()
                for item in items:
                    self.create_action_file(item)
            except Exception as e:
                self.logger.error(f'Error: {e}')
            time.sleep(self.check_interval)

class WhatsAppWatcher(BaseWatcher):
    """Watches WhatsApp for new important messages using Playwright-based WhatsApp Web automation."""

    def __init__(self, vault_path: str, session_path: str):
        super().__init__(vault_path, check_interval=30)
        self.session_path = Path(session_path)
        self.keywords = ['urgent', 'asap', 'invoice', 'payment', 'help']

        self.needs_action.mkdir(parents=True, exist_ok=True)

        # Set up logging - use direct logger configuration (works even after basicConfig is called)
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)
        # Clear existing handlers to avoid duplicates
        self.logger.handlers = []
        fh = logging.FileHandler(log_dir / f'whatsapp_watcher_{datetime.now().strftime("%Y%m%d")}.log')
        fh.setLevel(logging.INFO)
        fh.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
        self.logger.addHandler(fh)
        sh = logging.StreamHandler()
        sh.setLevel(logging.INFO)
        sh.setFormatter(logging.Formatter('%(message)s'))
        self.logger.addHandler(sh)

        self.processed_messages = set()
        self.login_flag_file = Path(session_path) / ".login_completed"

        # Browser state - kept alive across checks
        self.playwright = None
        self.context = None
        self.page = None
        self.is_logged_in = False

    def _ensure_browser(self):
        """Launch browser once and keep it alive. Only navigates to WA Web on first run."""
        from playwright.sync_api import sync_playwright

        if self.page is not None:
            return True

        self.logger.info("Launching browser for WhatsApp Web...")
        self.playwright = sync_playwright().start()

        has_session = self.login_flag_file.exists()

        self.context = self.playwright.chromium.launch_persistent_context(
            str(self.session_path),
            headless=False,
            args=['--no-sandbox', '--disable-gpu'],
        )

        self.page = self.context.pages[0] if self.context.pages else self.context.new_page()

        # Navigate to WhatsApp Web
        self.logger.info("Loading WhatsApp Web...")
        try:
            self.page.goto('https://web.whatsapp.com', timeout=90000, wait_until='domcontentloaded')
        except Exception as e:
            self.logger.warning(f"Navigation timeout: {e}")

        if not has_session:
            self.logger.info("="*60)
            self.logger.info("FIRST RUN: Please scan the QR code in the browser window")
            self.logger.info("1. Open WhatsApp on your phone")
            self.logger.info("2. Tap Menu/Settings > Linked Devices")
            self.logger.info("3. Tap 'Link a Device'")
            self.logger.info("4. Scan the QR code shown in the browser")
            self.logger.info("Waiting up to 120 seconds for login...")
            self.logger.info("="*60)

            # Wait for chat list to appear (indicates successful login)
            try:
                self.page.wait_for_selector('#side', timeout=120000)
                self.logger.info("Login successful! QR code scanned.")
                self.login_flag_file.parent.mkdir(parents=True, exist_ok=True)
                self.login_flag_file.touch()
                self.is_logged_in = True
                # Give WhatsApp time to fully sync
                self.page.wait_for_timeout(5000)
            except Exception as e:
                self.logger.error(f"Login timed out or failed: {e}")
                self._close_browser()
                return False
        else:
            self.logger.info("Existing session found, checking login status...")
            self.page.wait_for_timeout(10000)
            try:
                self.page.wait_for_selector('#side', timeout=15000)
                self.is_logged_in = True
                self.logger.info("Session is valid, logged in.")
            except:
                self.logger.warning("Session expired. Please re-scan QR code.")
                # Remove stale flag
                self.login_flag_file.unlink(missing_ok=True)
                # Wait for re-login
                self.logger.info("Waiting for re-login (scan QR code)...")
                try:
                    self.page.wait_for_selector('#side', timeout=120000)
                    self.is_logged_in = True
                    self.login_flag_file.touch()
                    self.logger.info("Re-login successful!")
                except:
                    self.logger.error("Re-login failed.")
                    self._close_browser()
                    return False

        self.page.wait_for_timeout(3000)
        return True

    def _close_browser(self):
        """Safely close browser."""
        try:
            if self.context:
                self.context.close()
        except:
            pass
        try:
            if self.playwright:
                self.playwright.stop()
        except:
            pass
        self.page = None
        self.context = None
        self.playwright = None

    def check_for_updates(self) -> List[Dict]:
        """Check WhatsApp Web for new important messages."""
        if not self._ensure_browser():
            return []

        if not self.is_logged_in:
            return []

        try:
            important_messages = []

            # Get all chat rows from the chat list panel (#side)
            chat_rows = self.page.query_selector_all('#side [role="row"]')

            if not chat_rows:
                # Fallback selector
                chat_rows = self.page.query_selector_all('[data-testid="chat-list"] [role="row"]')

            self.logger.info(f"Found {len(chat_rows)} chats in list")

            for chat in chat_rows:
                try:
                    chat_text = chat.inner_text().lower()

                    # Check for keywords in the chat preview
                    has_keyword = any(kw in chat_text for kw in self.keywords)

                    # Check for unread badge (green circle with number)
                    has_unread = False
                    try:
                        unread_badge = chat.query_selector('[data-testid="unread-count"], .CxUIE, .unread')
                        has_unread = unread_badge is not None
                    except:
                        pass

                    if has_keyword or has_unread:
                        # Extract sender name and message preview
                        lines = chat_text.strip().split('\n')
                        sender = lines[0] if len(lines) > 0 else "Unknown"
                        message_preview = ' '.join(lines[1:]) if len(lines) > 1 else chat_text

                        message_key = f"{sender}:{message_preview[:50]}"
                        if message_key not in self.processed_messages:
                            self.processed_messages.add(message_key)

                            important_messages.append({
                                'sender': sender,
                                'text': message_preview,
                                'has_keyword': has_keyword,
                                'has_unread': has_unread,
                                'timestamp': datetime.now().isoformat(),
                            })

                            self.logger.info(f"IMPORTANT: {sender} - {message_preview[:80]}...")

                except Exception as e:
                    self.logger.debug(f"Error processing chat row: {e}")
                    continue

            self.logger.info(f"Found {len(important_messages)} important WhatsApp messages")
            return important_messages

        except Exception as e:
            self.logger.error(f"Error checking WhatsApp: {e}")
            return []

    def create_action_file(self, message: Dict) -> Path:
        """Create an action file for an important WhatsApp message as specified in hackathon."""
        # Generate unique filename based on sender and timestamp
        sender = message.get('sender', 'Unknown').replace(" ", "_").replace("/", "_").replace("\\", "_")
        timestamp = int(time.time())

        action_filename = f'WHATSAPP_MSG_{sender}_{timestamp}.md'
        action_file = self.needs_action / action_filename

        # Create content in the format specified in the hackathon document
        content = f"""---
type: whatsapp_message
from: {message.get('sender', 'Unknown')}
received: {message.get('timestamp', datetime.now().isoformat())}
priority: high
status: pending
---

## WhatsApp Message Received

**From:** {message.get('sender', 'Unknown')}
**Received:** {message.get('timestamp', datetime.now().isoformat())}

### Message Preview
{message.get('text', 'No content')}

### Suggested Actions
- [ ] Review message content
- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Archive after processing

---
Posted by AI Employee - Silver Tier Implementation
WhatsApp message detected requiring attention
"""

        action_file.write_text(content)
        self.logger.info(f"Created WhatsApp action file: {action_filename}")

        return action_file


def main():
    """Main function to start the WhatsApp watcher."""
    # Get vault path from environment variable or use default
    vault_path = os.getenv('VAULT_PATH', './AI_Employee_Vault')
    session_path = os.getenv('WHATSAPP_SESSION_PATH', './whatsapp_session')

    # Create and start the WhatsApp watcher
    whatsapp_watcher = WhatsAppWatcher(vault_path, session_path)

    print(f"Starting WhatsApp Watcher...")
    print(f"Vault path: {vault_path}")
    print(f"Session path: {session_path}")
    print("Note: WhatsApp Web automation requires initial manual login")
    print("Press Ctrl+C to stop")

    try:
        whatsapp_watcher.run()
    except KeyboardInterrupt:
        print("\nStopping WhatsApp Watcher...")


if __name__ == "__main__":
    main()