"""
Approval Workflow for AI Employee

Implements human-in-the-loop approval workflow for sensitive actions.
This implements the approval workflow functionality as described in the Silver tier requirements.
"""

import time
import logging
from pathlib import Path
from datetime import datetime, timedelta
import os
from typing import Dict, Any, List

class ApprovalWorkflow:
    """Manages human-in-the-loop approval processes."""

    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'  # Directory where approved items go
        self.rejected = self.vault_path / 'Rejected'  # Directory where rejected items go
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'

        # Create directories if they don't exist
        self.pending_approval.mkdir(parents=True, exist_ok=True)
        self.approved.mkdir(parents=True, exist_ok=True)
        self.rejected.mkdir(parents=True, exist_ok=True)
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.done.mkdir(parents=True, exist_ok=True)

        # Set up logging - use direct logger configuration (works even after basicConfig is called)
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)
        # Clear existing handlers to avoid duplicates
        self.logger.handlers = []
        fh = logging.FileHandler(log_dir / f'approval_workflow_{datetime.now().strftime("%Y%m%d")}.log')
        fh.setLevel(logging.INFO)
        fh.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
        self.logger.addHandler(fh)
        sh = logging.StreamHandler()
        sh.setLevel(logging.INFO)
        sh.setFormatter(logging.Formatter('%(message)s'))
        self.logger.addHandler(sh)

        # Define approval thresholds based on company handbook
        self.approval_thresholds = {
            'payment_low': 100,      # USD
            'payment_medium': 500,   # USD
            'payment_high': 1000,    # USD
        }

    def create_approval_request(self, action_type: str, details: Dict[str, Any], reason: str = "") -> Path:
        """Create an approval request for sensitive actions."""
        timestamp = int(time.time())
        approval_filename = f'{action_type.upper()}_APPROVE_{timestamp}.md'
        approval_file = self.pending_approval / approval_filename

        approval_content = f"""---
type: approval_request
action: {action_type}
created: {datetime.now().isoformat()}
status: pending
reason: "{reason}"
---

# Approval Request

## Action Details
- **Type:** {action_type}
- **Created:** {datetime.now().isoformat()}
- **Status:** Pending

## Request Information
{self._format_action_details(details)}

## Approval Criteria
- [ ] Appropriate authorization level confirmed
- [ ] Financial impact assessed
- [ ] Risk evaluation completed
- [ ] Alignment with business goals verified

## Action Required
- [ ] Review the requested action
- [ ] Verify all details are correct
- [ ] Move to /Approved/ folder to authorize
- [ ] Move to /Rejected/ folder to deny
- [ ] Add comments if needed

## Next Steps
- If approved: Action will proceed automatically
- If rejected: Action will be cancelled
- If no action: Will remain pending for review
"""

        approval_file.write_text(approval_content)
        self.logger.info(f"Created approval request: {approval_filename}")
        return approval_file

    def _format_action_details(self, details: Dict[str, Any]) -> str:
        """Format action details for approval request."""
        formatted = ""
        for key, value in details.items():
            formatted += f"- **{key.replace('_', ' ').title()}:** {value}\n"
        return formatted

    def check_approval_thresholds(self, action_type: str, amount: float = 0, sensitivity: str = "low") -> bool:
        """Check if an action requires approval based on thresholds."""
        # Determine if approval is required based on action type and amount
        if action_type == 'payment':
            if amount > self.approval_thresholds['payment_low']:
                return True
        elif action_type == 'email_send':
            # Email to external parties might need approval
            if sensitivity == "high":
                return True
        elif action_type == 'social_post':
            # Business-related posts might need approval
            return True
        elif action_type == 'file_access':
            # Access to sensitive files needs approval
            return True

        return False

    def process_pending_approvals(self):
        """Check for and process any pending approvals that have been manually approved/rejected."""
        # Check the Approved folder for items that have been approved
        approved_files = list(self.approved.glob('*.md'))
        for approved_file in approved_files:
            try:
                self._handle_approved_item(approved_file)
            except Exception as e:
                self.logger.error(f"Error handling approved item {approved_file.name}: {e}")

        # Check the Rejected folder for items that have been rejected
        rejected_files = list(self.rejected.glob('*.md'))
        for rejected_file in rejected_files:
            try:
                self._handle_rejected_item(rejected_file)
            except Exception as e:
                self.logger.error(f"Error handling rejected item {rejected_file.name}: {e}")

    def _handle_approved_item(self, approved_file: Path):
        """Handle an item that has been approved."""
        # Read the approval request content
        content = approved_file.read_text(encoding='utf-8')

        # Extract action type and details
        action_type = self._extract_action_type(content)
        details = self._extract_action_details(content)

        # Log the approval
        self.logger.info(f"Approved item processed: {approved_file.name}")

        # Move to Done folder
        done_path = self.done / approved_file.name
        approved_file.rename(done_path)

        # Execute the approved action (this is where integration with other systems would happen)
        self.execute_approved_action(action_type, details)

    def _handle_rejected_item(self, rejected_file: Path):
        """Handle an item that has been rejected."""
        # Log the rejection
        self.logger.info(f"Rejected item processed: {rejected_file.name}")

        # Move to Done folder
        done_path = self.done / rejected_file.name
        rejected_file.rename(done_path)

        # Optionally, log the rejection for audit trail
        self.logger.info(f"Action rejected: {rejected_file.name}")

    def execute_approved_action(self, action_type: str, details: Dict[str, Any]):
        """Execute an action that has been approved."""
        self.logger.info(f"Executing approved action: {action_type}")

        # Based on action type, call the appropriate system
        if action_type == 'payment':
            self._execute_payment(details)
        elif action_type == 'email_send':
            self._execute_email_send(details)
        elif action_type == 'social_post':
            self._execute_social_post(details)
        elif action_type == 'file_access':
            self._execute_file_access(details)

    def _execute_payment(self, details: Dict[str, Any]):
        """Execute a payment action."""
        self.logger.info(f"Processing payment: {details.get('amount', 'N/A')} to {details.get('recipient', 'N/A')}")

    def _execute_email_send(self, details: Dict[str, Any]):
        """Execute an email send action."""
        self.logger.info(f"Sending email: {details.get('subject', 'N/A')} to {details.get('to', 'N/A')}")

    def _execute_social_post(self, details: Dict[str, Any]):
        """Execute a social media post action."""
        self.logger.info(f"Posting to social media: {details.get('platform', 'N/A')} - {details.get('content', 'N/A')[:50]}...")

    def _execute_file_access(self, details: Dict[str, Any]):
        """Execute a file access action."""
        self.logger.info(f"Accessing file: {details.get('file_path', 'N/A')}")

    def _extract_action_type(self, content: str) -> str:
        """Extract action type from approval request content."""
        # Simple extraction - in a real implementation would use more sophisticated parsing
        if 'action:' in content:
            start_idx = content.find('action:') + len('action:')
            end_idx = content.find('\n', start_idx)
            return content[start_idx:end_idx].strip().strip('"')
        return "unknown"

    def _extract_action_details(self, content: str) -> Dict[str, Any]:
        """Extract action details from approval request content."""
        # Simple extraction - in a real implementation would use more sophisticated parsing
        details = {}
        lines = content.split('\n')
        for line in lines:
            if '**' in line and ':' in line:
                # Extract key-value pairs from lines like "- **Key:** Value"
                try:
                    key_part = line.split('**')[1]
                    key = key_part.split('**')[0].strip()
                    value_part = line.split(':**')[1].strip()
                    details[key.lower().replace(' ', '_')] = value_part
                except IndexError:
                    continue
        return details

    def monitor_and_process(self):
        """Monitor pending approvals and process completed ones."""
        self.logger.info("Checking for pending approvals...")

        # Process any items that have been moved to Approved/Rejected folders
        self.process_pending_approvals()

        # Check for any new approval requests that need processing
        pending_requests = list(self.pending_approval.glob('*.md'))
        if pending_requests:
            self.logger.info(f"Found {len(pending_requests)} pending approval requests")

    def run(self, check_interval: int = 120):  # Check every 2 minutes
        """Main run loop for the approval workflow."""
        self.logger.info(f'Starting Approval Workflow (checking every {check_interval}s)')
        while True:
            try:
                self.monitor_and_process()
            except Exception as e:
                self.logger.error(f'Error in Approval Workflow: {e}')

            time.sleep(check_interval)


def main():
    """Main function to start the Approval Workflow."""
    # Get vault path from environment variable or use default
    vault_path = os.getenv('VAULT_PATH', './AI_Employee_Vault')

    # Create and start the Approval Workflow
    approval_workflow = ApprovalWorkflow(vault_path)

    print(f"Starting Approval Workflow...")
    print(f"Vault path: {vault_path}")
    print("Press Ctrl+C to stop")

    try:
        approval_workflow.run()
    except KeyboardInterrupt:
        print("\nStopping Approval Workflow...")


if __name__ == "__main__":
    main()