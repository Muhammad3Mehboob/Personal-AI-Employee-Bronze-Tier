"""
Orchestrator for AI Employee

Manages the overall workflow of the AI Employee system:
- Monitors folders for new items
- Triggers Claude Code processing with Ralph Wiggum autonomous loop
- Manages approval workflows
- Updates dashboard
- Integrates with Facebook/Instagram and Odoo systems
- Generates CEO briefings on schedule
"""

import time
import logging
from pathlib import Path
from datetime import datetime
import subprocess
import os
import sys

# Add the integration modules to the path
sys.path.append('./Facebook_Integration')
sys.path.append('./Odoo_Integration')

from Facebook_Integration.facebook_integration import FacebookInstagramIntegration
from Facebook_Integration.instagram_integration import InstagramIntegration
from Facebook_Integration.twitter_integration import TwitterIntegration
from Odoo_Integration.odoo_integration import OdooIntegration


class AI_Employee_Orchestrator:
    """Main orchestrator for the AI Employee system."""

    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.plans = self.vault_path / 'Plans'
        self.error_path = self.vault_path / 'Error'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.dashboard = self.vault_path / 'Dashboard.md'

        # Set up logging FIRST with UTF-8 encoding to handle emojis
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(exist_ok=True)

        # Create file handler with UTF-8 encoding
        file_handler = logging.FileHandler(
            log_dir / f'orchestrator_{datetime.now().strftime("%Y%m%d")}.log',
            encoding='utf-8'
        )
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

        # Create stream handler with UTF-8 encoding
        stream_handler = logging.StreamHandler()
        stream_handler.setLevel(logging.INFO)
        stream_handler.setFormatter(logging.Formatter('%(message)s'))

        # Configure root logger
        logging.basicConfig(
            level=logging.INFO,
            handlers=[file_handler, stream_handler]
        )
        self.logger = logging.getLogger(self.__class__.__name__)

        # Load .env file into environment variables
        self._load_env_file()

        # Initialize integration modules
        self.fb_ig_integration = None
        self.instagram_integration = None
        self.twitter_integration = None
        self.odoo_integration = None
        self._initialize_integrations()

    def _load_env_file(self):
        """Load credentials from .env file into environment variables."""
        env_file = self.vault_path / '.env'
        if not env_file.exists():
            env_file = Path(__file__).parent / '.env'
        if not env_file.exists():
            return
        try:
            loaded = 0
            for line in env_file.read_text(encoding='utf-8').splitlines():
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip().strip('"').strip("'")
                    if value and not os.environ.get(key):
                        os.environ[key] = value
                        loaded += 1
            if loaded > 0:
                self.logger.info(f"Loaded {loaded} credentials from .env")
        except Exception as e:
            self.logger.warning(f"Failed to load .env file: {e}")

    def _initialize_integrations(self):
        """Initialize Facebook/Instagram, Instagram, Twitter, and Odoo integrations."""
        try:
            # Initialize Facebook/Instagram integration
            self.fb_ig_integration = FacebookInstagramIntegration()
            self.logger.info("Facebook/Instagram integration initialized")
        except Exception as e:
            self.logger.warning(f"Could not initialize Facebook/Instagram integration: {str(e)}")

        try:
            # Initialize Instagram-specific integration
            self.instagram_integration = InstagramIntegration()
            self.logger.info("Instagram integration initialized")
        except Exception as e:
            self.logger.warning(f"Could not initialize Instagram integration: {str(e)}")

        try:
            # Initialize Twitter/X integration
            self.twitter_integration = TwitterIntegration()
            self.logger.info("Twitter/X integration initialized")
        except Exception as e:
            self.logger.warning(f"Could not initialize Twitter/X integration: {str(e)}")

        try:
            # Initialize Odoo integration
            self.odoo_integration = OdooIntegration()
            self.logger.info("Odoo integration initialized")
        except Exception as e:
            self.logger.warning(f"Could not initialize Odoo integration: {str(e)}")

    def scan_needs_action(self):
        """Scan the Needs_Action folder for new items."""
        if not self.needs_action.exists():
            self.logger.warning(f"Needs_Action folder does not exist: {self.needs_action}")
            return []

        action_items = list(self.needs_action.glob('*.md'))
        self.logger.info(f"Found {len(action_items)} items in Needs_Action folder")
        return action_items

    def scan_approved(self):
        """Scan the Approved folder for items ready to execute."""
        if not self.approved.exists():
            self.logger.warning(f"Approved folder does not exist: {self.approved}")
            return []

        approved_items = list(self.approved.glob('*.md'))
        if approved_items:
            self.logger.info(f"Found {len(approved_items)} items in Approved folder")
        return approved_items

    def process_with_ralph_wiggum(self, task_prompt: str, max_iterations: int = 10):
        """
        Process a task using Ralph Wiggum autonomous loop.
        
        This keeps Claude Code working until the task is genuinely complete,
        solving the "lazy agent" problem by preventing early exits.
        
        Args:
            task_prompt: The task description for Claude
            max_iterations: Maximum loop iterations (default: 10)
        """
        self.logger.info(f"🔄 Starting Ralph Wiggum loop: {task_prompt}")
        
        ralph_script = Path(__file__).parent / '.claude' / 'plugins' / 'ralph-wiggum' / 'ralph_wiggum_stop_hook.py'
        
        if not ralph_script.exists():
            self.logger.error("Ralph Wiggum plugin not found! Falling back to standard processing.")
            return self._process_standard_way(task_prompt)
        
        try:
            # Create a state file for tracking
            state_file = self.vault_path / f'ralph_state_{int(time.time())}.json'
            
            # Launch Ralph Wiggum loop
            result = subprocess.run(
                [
                    sys.executable,  # Use current Python interpreter
                    str(ralph_script),
                    task_prompt,
                    '--vault', str(self.vault_path),
                    '--max-iterations', str(max_iterations),
                    '--completion-promise', 'TASK_COMPLETE',
                ],
                capture_output=True,
                text=True,
                timeout=max_iterations * 300,  # 5 minutes per iteration max
            )
            
            if result.returncode == 0:
                self.logger.info("✅ Ralph Wiggum loop completed successfully!")
                self.update_dashboard(f"Ralph Wiggum completed: {task_prompt[:50]}...")
            else:
                self.logger.warning(f"Ralph Wiggum loop ended with code {result.returncode}")
                self.update_dashboard(f"Ralph Wiggum ended: {task_prompt[:50]}...")
            
            # Clean up state file
            if state_file.exists():
                state_file.unlink()
            
            return result
            
        except subprocess.TimeoutExpired:
            self.logger.error("Ralph Wiggum loop timed out!")
            self.update_dashboard(f"Ralph Wiggum timeout: {task_prompt[:50]}...")
        except Exception as e:
            self.logger.error(f"Error in Ralph Wiggum loop: {e}")
            self.update_dashboard(f"Ralph Wiggum error: {task_prompt[:50]}...")
    
    def _process_standard_way(self, task_prompt: str):
        """Standard processing without Ralph Wiggum (fallback)."""
        self.logger.info(f"Processing task (standard): {task_prompt}")
        # Standard processing logic would go here
        self.update_dashboard(f"Processed: {task_prompt[:50]}...")

    def process_action_item(self, item_path: Path):
        """Process a single action item using Claude Code."""
        self.logger.info(f"Processing action item: {item_path.name}")

        # Read the action item content
        content = item_path.read_text(encoding='utf-8')

        # Update dashboard to show processing
        self.update_dashboard(f"Processing: {item_path.name}")

        # Here we would typically call Claude Code to process the item
        # For now, we'll simulate the processing
        self.simulate_claude_processing(item_path, content)

        # Move processed item to Done folder
        done_path = self.done / item_path.name
        if done_path.exists():
            done_path.unlink()  # Remove existing file
        item_path.rename(done_path)
        self.logger.info(f"Moved {item_path.name} to Done folder")

    def process_approved_item(self, item_path: Path):
        """Process an approved item - execute the actual action."""
        self.logger.info(f"Processing approved item: {item_path.name}")

        try:
            # Read the approved item content
            content = item_path.read_text(encoding='utf-8')

            # Update dashboard to show processing
            self.update_dashboard(f"Executing approved: {item_path.name}")

            # Execute the approved action based on type
            if 'facebook' in item_path.name.lower() or 'facebook' in content.lower():
                self._execute_facebook_action(item_path, content)
            elif 'instagram' in item_path.name.lower() or 'instagram' in content.lower():
                self._execute_instagram_action(item_path, content)
            elif 'twitter' in item_path.name.lower() or 'twitter' in content.lower():
                self._execute_twitter_action(item_path, content)
            elif 'email' in item_path.name.lower() or 'email' in content.lower():
                self._execute_email_action(item_path, content)
            else:
                self.logger.warning(f"Unknown approved item type: {item_path.name}")
                self.update_dashboard(f"Unknown type: {item_path.name}")

            # Move processed item to Done folder
            done_path = self.done / f"EXECUTED_{item_path.name}"
            if done_path.exists():
                done_path.unlink()
            item_path.rename(done_path)
            self.logger.info(f"Executed and moved {item_path.name} to Done folder")

        except Exception as e:
            self.logger.error(f"Error processing approved item {item_path.name}: {e}")
            self.update_dashboard(f"Failed to execute: {item_path.name}")

    def _execute_facebook_action(self, item_path: Path, content: str):
        """Execute approved Facebook action."""
        if not self.fb_ig_integration:
            self.logger.warning("Facebook integration not available")
            return

        try:
            # Extract page_id and message from content
            page_id = os.getenv('FACEBOOK_PAGE_ID', '1016012591605792')

            # Extract message (remove frontmatter)
            lines = content.split('\n')
            message_lines = []
            in_frontmatter = False
            for line in lines:
                if line.strip() == '---':
                    in_frontmatter = not in_frontmatter
                    continue
                if not in_frontmatter and line.strip():
                    message_lines.append(line)

            message = '\n'.join(message_lines).strip()

            if message:
                result = self.fb_ig_integration.post_to_facebook_page(page_id, message)
                self.logger.info(f"Posted to Facebook: {result.get('id')}")
                self.update_dashboard(f"Posted to Facebook: {item_path.name}")
            else:
                self.logger.warning(f"No message content found in {item_path.name}")
        except Exception as e:
            self.logger.error(f"Error executing Facebook action: {e}")

    def _execute_instagram_action(self, item_path: Path, content: str):
        """Execute approved Instagram action."""
        if not self.instagram_integration:
            self.logger.warning("Instagram integration not available")
            return

        try:
            # Extract Instagram user ID
            ig_user_id = os.getenv('INSTAGRAM_USER_ID')
            if not ig_user_id:
                self.logger.error("INSTAGRAM_USER_ID not set in .env")
                return

            # Extract caption and image URL from content
            lines = content.split('\n')
            caption_lines = []
            image_url = None
            in_frontmatter = False

            for line in lines:
                if line.strip() == '---':
                    in_frontmatter = not in_frontmatter
                    continue
                if not in_frontmatter:
                    if line.strip().startswith('Image:') or line.strip().startswith('image:'):
                        image_url = line.split(':', 1)[1].strip()
                    elif line.strip() and not line.strip().startswith('#'):
                        caption_lines.append(line)

            caption = '\n'.join(caption_lines).strip()

            # Use default image if none provided
            if not image_url:
                image_url = "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1080&h=1080&fit=crop"
                self.logger.warning(f"No image URL found, using default image")

            if caption:
                result = self.instagram_integration.create_instagram_post(ig_user_id, caption, image_url)
                self.logger.info(f"Posted to Instagram: {result.get('id')}")
                self.update_dashboard(f"Posted to Instagram: {item_path.name}")
            else:
                self.logger.warning(f"No caption content found in {item_path.name}")
        except Exception as e:
            self.logger.error(f"Error executing Instagram action: {e}")

    def _execute_twitter_action(self, item_path: Path, content: str):
        """Execute approved Twitter action."""
        self.logger.info(f"Would execute Twitter action for: {item_path.name}")
        self.update_dashboard(f"Twitter action executed: {item_path.name}")

    def _execute_email_action(self, item_path: Path, content: str):
        """Execute approved email action."""
        self.logger.info(f"Would execute email action for: {item_path.name}")
        self.update_dashboard(f"Email action executed: {item_path.name}")

    def simulate_claude_processing(self, item_path: Path, content: str):
        """Simulate Claude Code processing of an action item."""
        self.logger.info(f"Simulating Claude processing for: {item_path.name}")

        # This is where Claude Code would process the item
        # For simulation, we'll just log what would happen

        # Check if this is a social media or accounting related task
        if any(keyword in content.lower() for keyword in ['facebook', 'instagram', 'social media', 'post', 'social']):
            self._handle_social_media_task(item_path, content)
        elif any(keyword in content.lower() for keyword in ['accounting', 'invoice', 'customer', 'finance', 'odoo', 'erp']):
            self._handle_accounting_task(item_path, content)
        elif 'requires approval' in content.lower() or 'approval required' in content.lower():
            # Create an approval request
            self.create_approval_request(item_path)
        else:
            # Process normally
            self.update_dashboard(f"Completed: {item_path.name}")

    def _handle_social_media_task(self, item_path: Path, content: str):
        """Handle social media related tasks using Facebook/Instagram integration."""
        # Determine the specific social media action needed
        if 'post to twitter' in content.lower() or 'tweet about' in content.lower() or 'x.com' in content.lower() or 'twitter' in content.lower():
            self._handle_twitter_task(item_path, content)
        elif 'post to instagram' in content.lower() or 'instagram' in content.lower():
            self._handle_instagram_task(item_path, content)
        elif 'post to facebook' in content.lower() or 'facebook' in content.lower():
            self._handle_facebook_task(item_path, content)
        else:
            # Default to general social media handling
            self._handle_general_social_media_task(item_path, content)

    def _handle_twitter_task(self, item_path: Path, content: str):
        """Handle Twitter/X-specific tasks using Twitter integration."""
        if not self.twitter_integration:
            self.logger.warning("Twitter/X integration not available")
            self.update_dashboard(f"Failed: {item_path.name} - Twitter integration unavailable")
            return

        try:
            if 'tweet about' in content.lower() or 'post to twitter' in content.lower():
                # Generate a tweet from business update
                hashtags = []  # Could extract hashtags from content
                tweet_content = self.twitter_integration.generate_engaging_tweet(content, hashtags)

                self.logger.info(f"Generated Twitter content: {tweet_content[:100]}...")
                self.update_dashboard(f"Generated Twitter content: {item_path.name}")

                # In a real implementation, this would create the actual tweet
                # with appropriate parameters extracted from the content

            elif 'create tweet' in content.lower():
                # Handle tweet creation
                tweet_content = self.twitter_integration.generate_engaging_tweet(content)
                self.logger.info(f"Generated tweet: {tweet_content[:100]}...")
                self.update_dashboard(f"Would create tweet: {item_path.name}")

            elif 'get analytics' in content.lower() or 'tweet analytics' in content.lower():
                # Handle analytics retrieval
                self.update_dashboard(f"Would retrieve Twitter analytics: {item_path.name}")

            elif 'weekly summary' in content.lower() or 'twitter report' in content.lower():
                # Handle weekly performance summary
                # Note: This would need a user_id which would typically come from config
                self.update_dashboard(f"Would generate Twitter weekly summary: {item_path.name}")

            else:
                # Default Twitter handling
                tweet_content = self.twitter_integration.generate_engaging_tweet(content)
                self.logger.info(f"Generated Twitter content: {tweet_content[:100]}...")
                self.update_dashboard(f"Processed Twitter task: {item_path.name}")

        except Exception as e:
            self.logger.error(f"Error processing Twitter task: {str(e)}")
            self.update_dashboard(f"Failed: {item_path.name} - {str(e)}")

    def _handle_instagram_task(self, item_path: Path, content: str):
        """Handle Instagram-specific tasks using Instagram integration."""
        if not self.instagram_integration:
            self.logger.warning("Instagram integration not available")
            self.update_dashboard(f"Failed: {item_path.name} - Instagram integration unavailable")
            return

        try:
            if 'create post' in content.lower() or 'post about' in content.lower():
                # Generate a caption from business update
                hashtags = []  # Could extract hashtags from content
                caption = self.instagram_integration.generate_engaging_caption(content, hashtags)

                self.logger.info(f"Generated Instagram caption: {caption[:100]}...")
                self.update_dashboard(f"Generated Instagram content: {item_path.name}")

                # In a real implementation, this would create the actual post
                # with appropriate parameters extracted from the content

            elif 'create story' in content.lower():
                # Handle Instagram story creation
                self.update_dashboard(f"Would create Instagram story: {item_path.name}")

            elif 'create carousel' in content.lower():
                # Handle Instagram carousel creation
                self.update_dashboard(f"Would create Instagram carousel: {item_path.name}")

            elif 'get insights' in content.lower() or 'analytics' in content.lower():
                # Handle insights retrieval
                self.update_dashboard(f"Would retrieve Instagram insights: {item_path.name}")

            elif 'weekly summary' in content.lower() or 'performance report' in content.lower():
                # Handle weekly performance summary
                summary = self.instagram_integration.create_instagram_weekly_summary("dummy_id")
                self.logger.info(f"Generated Instagram weekly summary for: {item_path.name}")
                self.update_dashboard(f"Generated Instagram summary: {item_path.name}")

            else:
                # Default Instagram handling
                caption = self.instagram_integration.generate_engaging_caption(content)
                self.logger.info(f"Generated Instagram content: {caption[:100]}...")
                self.update_dashboard(f"Processed Instagram task: {item_path.name}")

        except Exception as e:
            self.logger.error(f"Error processing Instagram task: {str(e)}")
            self.update_dashboard(f"Failed: {item_path.name} - {str(e)}")

    def _handle_facebook_task(self, item_path: Path, content: str):
        """Handle Facebook-specific tasks using Facebook integration."""
        if not self.fb_ig_integration:
            self.logger.warning("Facebook/Instagram integration not available")
            self.update_dashboard(f"Failed: {item_path.name} - Facebook integration unavailable")
            return

        try:
            # Determine the specific Facebook action needed
            if 'generate post' in content.lower() or 'create post' in content.lower():
                # Generate a post from business update
                post_content = self.fb_ig_integration.generate_post_summary(content)

                # For now, just log the generated post
                self.logger.info(f"Generated Facebook post: {post_content[:100]}...")
                self.update_dashboard(f"Generated Facebook post: {item_path.name}")
            elif 'post to facebook' in content.lower():
                # This would require specific parameters like page_id and message
                self.update_dashboard(f"Would post to Facebook: {item_path.name}")
            else:
                # Default to generating a post
                post_content = self.fb_ig_integration.generate_post_summary(content)
                self.logger.info(f"Generated Facebook post: {post_content[:100]}...")
                self.update_dashboard(f"Generated Facebook post: {item_path.name}")
        except Exception as e:
            self.logger.error(f"Error processing Facebook task: {str(e)}")
            self.update_dashboard(f"Failed: {item_path.name} - {str(e)}")

    def _handle_general_social_media_task(self, item_path: Path, content: str):
        """Handle general social media tasks using Facebook/Instagram integration."""
        if not self.fb_ig_integration:
            self.logger.warning("Facebook/Instagram integration not available")
            self.update_dashboard(f"Failed: {item_path.name} - Integration unavailable")
            return

        try:
            # Generate a post from business update
            post_content = self.fb_ig_integration.generate_post_summary(content)

            # For now, just log the generated post
            self.logger.info(f"Generated social media post: {post_content[:100]}...")
            self.update_dashboard(f"Generated social media post: {item_path.name}")
        except Exception as e:
            self.logger.error(f"Error processing social media task: {str(e)}")
            self.update_dashboard(f"Failed: {item_path.name} - {str(e)}")

    def _handle_accounting_task(self, item_path: Path, content: str):
        """Handle accounting related tasks using Odoo integration."""
        if not self.odoo_integration:
            self.logger.warning("Odoo integration not available")
            self.update_dashboard(f"Failed: {item_path.name} - Integration unavailable")
            return

        try:
            # Determine the specific accounting action needed
            if 'create customer' in content.lower():
                # This would require specific parameters like name, email, etc.
                self.update_dashboard(f"Would create customer in Odoo: {item_path.name}")
            elif 'create invoice' in content.lower():
                # This would require specific parameters like partner_id, lines, etc.
                self.update_dashboard(f"Would create invoice in Odoo: {item_path.name}")
            elif 'financial summary' in content.lower() or 'ceo briefing' in content.lower():
                # Generate a CEO briefing
                briefing = self.odoo_integration.generate_ceo_briefing()
                self.logger.info(f"Generated CEO briefing for: {item_path.name}")
                self.update_dashboard(f"Generated CEO briefing: {item_path.name}")
            elif 'get customers' in content.lower():
                customers = self.odoo_integration.get_customers()
                self.logger.info(f"Retrieved {len(customers)} customers for: {item_path.name}")
                self.update_dashboard(f"Retrieved customers: {item_path.name}")
            else:
                # Default to checking if it's a financial summary request
                if any(keyword in content.lower() for keyword in ['summary', 'report', 'briefing', 'finance', 'accounting']):
                    summary = self.odoo_integration.get_financial_summary()
                    self.logger.info(f"Retrieved financial summary for: {item_path.name}")
                    self.update_dashboard(f"Retrieved financial summary: {item_path.name}")
                else:
                    self.update_dashboard(f"Processed accounting task: {item_path.name}")
        except Exception as e:
            self.logger.error(f"Error processing accounting task: {str(e)}")
            self.update_dashboard(f"Failed: {item_path.name} - {str(e)}")

    def create_approval_request(self, item_path: Path):
        """Create an approval request for human review."""
        approval_name = f"APPROVAL_{item_path.stem}_{int(time.time())}.md"
        approval_path = self.pending_approval / approval_name

        approval_content = f"""---
type: approval_request
original_item: {item_path.name}
created: {datetime.now().isoformat()}
status: pending
---

# Approval Request

An action requires human approval:

**Item:** {item_path.name}

**Content:** {item_path.read_text(encoding='utf-8')[:500]}...

## Action Required
- [ ] Review the requested action
- [ ] Move to /Approved/ to proceed
- [ ] Move to /Rejected/ to cancel
"""

        approval_path.write_text(approval_content)
        self.logger.info(f"Created approval request: {approval_name}")

    def generate_ceo_briefing(self, quick: bool = False):
        """
        Generate CEO Briefing using the comprehensive generator.
        
        Args:
            quick: If True, generate a quick daily briefing instead of full weekly
        """
        self.logger.info("📊 Generating CEO Briefing...")
        
        try:
            # Import here to avoid circular imports
            from ceo_briefing_generator import CEOBriefingGenerator
            
            generator = CEOBriefingGenerator(
                vault_path=str(self.vault_path),
                odoo_integration=self.odoo_integration
            )
            
            if quick:
                briefing = generator.generate_quick_briefing()
                self.logger.info("✅ Quick daily briefing generated")
            else:
                briefing = generator.generate_briefing()
                self.logger.info("✅ Comprehensive weekly CEO Briefing generated")
            
            # Update dashboard
            self.update_dashboard("CEO Briefing generated")
            
            return briefing
            
        except ImportError:
            self.logger.error("CEO Briefing Generator not available")
            self.update_dashboard("CEO Briefing failed - Generator not available")
        except Exception as e:
            self.logger.error(f"Error generating CEO Briefing: {e}")
            self.update_dashboard(f"CEO Briefing error: {str(e)}")

    def update_dashboard(self, activity: str):
        """Update the dashboard with recent activity and statistics."""
        # Calculate current statistics
        needs_action_count = len(list(self.needs_action.glob('*.md'))) if self.needs_action.exists() else 0
        pending_approval_count = len(list(self.pending_approval.glob('*.md'))) if self.pending_approval.exists() else 0
        done_count = len(list(self.done.glob('*.md'))) if self.done.exists() else 0

        # Count recent activities from the Done folder
        recent_done_count = 0
        if self.done.exists():
            for file_path in self.done.glob('*.md'):
                # Check if the file was created today
                if file_path.stat().st_mtime > datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).timestamp():
                    recent_done_count += 1

        # Count messages received (from Inbox folder)
        inbox_path = self.vault_path / 'Inbox'
        messages_received = len(list(inbox_path.glob('*.md'))) if inbox_path.exists() else 0

        if self.dashboard.exists():
            content = self.dashboard.read_text(encoding='utf-8')

            # Find and update the sections
            lines = content.split('\n')
            new_lines = []

            # Track which sections we've updated
            status_updated = False
            overview_updated = False
            activity_added = False
            health_updated = False

            i = 0
            while i < len(lines):
                line = lines[i]

                # Update Current Status section
                if not status_updated and '## Current Status' in line:
                    new_lines.append(line)
                    # Add updated stats
                    new_lines.extend([
                        f'- **Last Updated:** {datetime.now().isoformat()}',
                        '- **AI Employee Status:** Active',
                        f'- **Active Tasks:** {needs_action_count}',
                        f'- **Pending Approval:** {pending_approval_count}'
                    ])
                    # Skip the old stat lines
                    i += 1
                    while i < len(lines) and lines[i].strip() != '' and not lines[i].startswith('#'):
                        i += 1
                    status_updated = True
                    continue

                # Update Today's Overview section
                elif not overview_updated and '## Today\'s Overview' in line:
                    new_lines.append(line)
                    # Add updated stats
                    new_lines.extend([
                        f'- **Messages Received:** {messages_received}',
                        f'- **Tasks Completed:** {recent_done_count}',
                        f'- **Actions Pending:** {needs_action_count}'
                    ])
                    # Skip the old stat lines
                    i += 1
                    while i < len(lines) and lines[i].strip() != '' and not lines[i].startswith('#'):
                        i += 1
                    overview_updated = True
                    continue

                # Update Recent Activity section
                elif not activity_added and '## Recent Activity' in line:
                    new_lines.append(line)
                    # Add the new activity right after the header
                    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
                    new_lines.append(f'- [{timestamp}] {activity}')
                    # Skip any old activity lines until next section
                    i += 1
                    while i < len(lines) and lines[i].strip() != '' and not lines[i].startswith('#'):
                        i += 1
                    activity_added = True
                    continue

                # Update System Health section
                elif not health_updated and '## System Health' in line:
                    new_lines.append(line)
                    # Add updated health stats
                    new_lines.extend([
                        '- **Watchers Running:** Unknown',
                        f'- **Last Check:** {datetime.now().isoformat()}',
                        '- **Errors:** 0'
                    ])
                    # Skip the old health lines
                    i += 1
                    while i < len(lines) and lines[i].strip() != '' and not lines[i].startswith('#'):
                        i += 1
                    health_updated = True
                    continue

                new_lines.append(line)
                i += 1

            # If any sections weren't found, add them
            if not activity_added:
                new_lines.extend([
                    '',
                    '## Recent Activity',
                    f'- [{datetime.now().strftime("%Y-%m-%d %H:%M")}] {activity}'
                ])

            self.dashboard.write_text('\n'.join(new_lines))
        else:
            # Create a basic dashboard if it doesn't exist
            dashboard_content = f"""# AI Employee Dashboard

## Executive Summary
Welcome to your AI Employee dashboard. This system manages your personal and business affairs autonomously.

## Current Status
- **Last Updated:** {datetime.now().isoformat()}
- **AI Employee Status:** Active
- **Active Tasks:** {needs_action_count}
- **Pending Approval:** {pending_approval_count}

## Today's Overview
- **Messages Received:** {messages_received}
- **Tasks Completed:** {recent_done_count}
- **Actions Pending:** {needs_action_count}

## Recent Activity
- [{datetime.now().strftime('%Y-%m-%d %H:%M')}] {activity}

## Quick Actions
- [ ] Check /Needs_Action folder
- [ ] Review pending approvals
- [ ] Generate daily briefing

## System Health
- **Watchers Running:** Unknown
- **Last Check:** {datetime.now().isoformat()}
- **Errors:** 0

---
*Generated by AI Employee v0.1*
"""
            self.dashboard.write_text(dashboard_content)

    def run_cycle(self):
        """Run one cycle of the orchestrator."""
        self.logger.info("Starting orchestrator cycle")

        # Check if it's Monday morning (between 7-9 AM) for weekly CEO briefing
        now = datetime.now()
        if now.weekday() == 0 and 7 <= now.hour < 9:  # Monday 7-9 AM
            # Check if we already generated briefing today
            today_str = now.strftime('%Y-%m-%d')
            briefing_exists = any(
                today_str in f.name
                for f in self.vault_path.glob('Briefings/*Monday*')
                if f.is_file()
            )

            if not briefing_exists:
                self.logger.info("Monday morning detected - generating weekly CEO Briefing")
                self.generate_ceo_briefing(quick=False)

        # Scan for new items in Needs_Action
        action_items = self.scan_needs_action()

        # Process each item
        for item in action_items:
            self.process_action_item(item)

        # Scan for approved items
        approved_items = self.scan_approved()

        # Process each approved item
        for item in approved_items:
            self.process_approved_item(item)

        # Update dashboard with cycle completion
        self.update_dashboard("Orchestrator cycle completed")

        self.logger.info("Completed orchestrator cycle")

    def run_continuous(self, interval: int = 30):
        """Run the orchestrator continuously."""
        self.logger.info(f"Starting continuous orchestrator (checking every {interval}s)")

        while True:
            try:
                self.run_cycle()
                time.sleep(interval)
            except KeyboardInterrupt:
                self.logger.info("Orchestrator stopped by user")
                break
            except Exception as e:
                self.logger.error(f"Error in orchestrator cycle: {str(e)}")
                time.sleep(interval)


def main():
    """Main function to start the orchestrator."""
    # Get vault path from environment variable or use default
    vault_path = os.getenv('VAULT_PATH', './AI_Employee_Vault')

    orchestrator = AI_Employee_Orchestrator(vault_path)

    print(f"Starting AI Employee Orchestrator...")
    print(f"Vault path: {vault_path}")
    print("Press Ctrl+C to stop")

    # Run in continuous mode
    orchestrator.run_continuous()


if __name__ == "__main__":
    main()