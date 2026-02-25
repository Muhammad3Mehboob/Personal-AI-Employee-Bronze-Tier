"""
Orchestrator for AI Employee

Manages the overall workflow of the AI Employee system:
- Monitors folders for new items
- Triggers Claude Code processing
- Manages approval workflows
- Updates dashboard
"""

import time
import logging
from pathlib import Path
from datetime import datetime
import subprocess
import os

class AI_Employee_Orchestrator:
    """Main orchestrator for the AI Employee system."""

    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.plans = self.vault_path / 'Plans'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.dashboard = self.vault_path / 'Dashboard.md'

        # Set up logging
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(exist_ok=True)
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_dir / f'orchestrator_{datetime.now().strftime("%Y%m%d")}.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(self.__class__.__name__)

    def scan_needs_action(self):
        """Scan the Needs_Action folder for new items."""
        if not self.needs_action.exists():
            self.logger.warning(f"Needs_Action folder does not exist: {self.needs_action}")
            return []

        action_items = list(self.needs_action.glob('*.md'))
        self.logger.info(f"Found {len(action_items)} items in Needs_Action folder")
        return action_items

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
        item_path.rename(done_path)
        self.logger.info(f"Moved {item_path.name} to Done folder")

    def simulate_claude_processing(self, item_path: Path, content: str):
        """Simulate Claude Code processing of an action item."""
        self.logger.info(f"Simulating Claude processing for: {item_path.name}")

        # This is where Claude Code would process the item
        # For simulation, we'll just log what would happen

        # Look for special processing instructions in the content
        if 'requires approval' in content.lower() or 'approval required' in content.lower():
            # Create an approval request
            self.create_approval_request(item_path)
        else:
            # Process normally
            self.update_dashboard(f"Completed: {item_path.name}")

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

    def update_dashboard(self, activity: str):
        """Update the dashboard with recent activity."""
        if self.dashboard.exists():
            content = self.dashboard.read_text(encoding='utf-8')

            # Find the recent activity section and add the new activity
            lines = content.split('\n')
            new_lines = []
            activity_added = False

            for line in lines:
                new_lines.append(line)
                if '## Recent Activity' in line:
                    # Add the new activity right after the header
                    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
                    new_lines.append(f'- [{timestamp}] {activity}')
                    activity_added = True

            # If we didn't find the section, append it at the end
            if not activity_added:
                new_lines.extend([
                    '',
                    '## Recent Activity',
                    f'- [{timestamp}] {activity}'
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
- **Active Tasks:** 0
- **Pending Approval:** 0

## Today's Overview
- **Messages Received:** 0
- **Tasks Completed:** 0
- **Actions Pending:** 0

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

        # Scan for new items in Needs_Action
        action_items = self.scan_needs_action()

        # Process each item
        for item in action_items:
            self.process_action_item(item)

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