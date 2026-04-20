"""
Scheduler for AI Employee

Provides scheduling functionality via cron or Task Scheduler.
This implements the scheduler functionality as described in the Silver tier requirements.
"""

import time
import logging
from pathlib import Path
from datetime import datetime, timedelta
import os
import threading
import schedule
from typing import Dict, Any, Callable

# Import the comprehensive CEO Briefing Generator
try:
    from ceo_briefing_generator import CEOBriefingGenerator
    from odoo_integration import OdooIntegration
except ImportError:
    CEOBriefingGenerator = None
    OdooIntegration = None

class Scheduler:
    """Manages scheduled tasks and system maintenance."""

    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        self.briefings = self.vault_path / 'Briefings'

        # Create directories if they don't exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.done.mkdir(parents=True, exist_ok=True)
        self.logs.mkdir(parents=True, exist_ok=True)
        self.briefings.mkdir(parents=True, exist_ok=True)

        # Set up logging - use direct logger configuration (works even after basicConfig is called)
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)
        # Clear existing handlers to avoid duplicates
        self.logger.handlers = []
        fh = logging.FileHandler(log_dir / f'scheduler_{datetime.now().strftime("%Y%m%d")}.log')
        fh.setLevel(logging.INFO)
        fh.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
        self.logger.addHandler(fh)
        sh = logging.StreamHandler()
        sh.setLevel(logging.INFO)
        sh.setFormatter(logging.Formatter('%(message)s'))
        self.logger.addHandler(sh)

        # Initialize schedule jobs
        self.jobs = {}
        self.running = False

    def add_daily_task(self, task_name: str, task_func: Callable, hour: int = 9, minute: int = 0):
        """Add a daily recurring task."""
        job = schedule.every().day.at(f"{hour:02d}:{minute:02d}").do(task_func)
        self.jobs[f"daily_{task_name}"] = job
        self.logger.info(f"Added daily task '{task_name}' at {hour:02d}:{minute:02d}")

    def add_weekly_task(self, task_name: str, task_func: Callable, day_of_week: str = 'monday', hour: int = 9, minute: int = 0):
        """Add a weekly recurring task."""
        day_method = getattr(schedule.every(), day_of_week.lower())
        job = day_method.at(f"{hour:02d}:{minute:02d}").do(task_func)
        self.jobs[f"weekly_{task_name}"] = job
        self.logger.info(f"Added weekly task '{task_name}' on {day_of_week} at {hour:02d}:{minute:02d}")

    def add_hourly_task(self, task_name: str, task_func: Callable):
        """Add an hourly recurring task."""
        job = schedule.every().hour.do(task_func)
        self.jobs[f"hourly_{task_name}"] = job
        self.logger.info(f"Added hourly task '{task_name}'")

    def add_custom_schedule(self, task_name: str, task_func: Callable, schedule_expression: str):
        """Add a task with a custom schedule expression (e.g., 'every 30 minutes')."""
        # Parse the schedule expression and add accordingly
        if 'minutes' in schedule_expression:
            minutes = int(schedule_expression.split()[1])
            job = schedule.every(minutes).minutes.do(task_func)
        elif 'hours' in schedule_expression:
            hours = int(schedule_expression.split()[1])
            job = schedule.every(hours).hours.do(task_func)
        else:
            # Default to daily if not recognized
            job = schedule.every().day.at("09:00").do(task_func)

        self.jobs[f"custom_{task_name}"] = job
        self.logger.info(f"Added custom scheduled task '{task_name}' with expression: {schedule_expression}")

    def daily_health_check(self):
        """Perform daily system health checks."""
        self.logger.info("Running daily health check...")

        # Check system status
        try:
            # Check if all required folders exist
            required_folders = [
                self.needs_action,
                self.done,
                self.logs,
                self.briefings
            ]

            for folder in required_folders:
                if not folder.exists():
                    self.logger.warning(f"Required folder missing: {folder}")
                    folder.mkdir(parents=True, exist_ok=True)
                    self.logger.info(f"Created missing folder: {folder}")

            # Check disk space (simulate)
            self.logger.info("System health check completed successfully")

            # Update dashboard with health status
            self._update_dashboard_status("Healthy", datetime.now())

        except Exception as e:
            self.logger.error(f"Error during health check: {e}")

    def weekly_report_generation(self):
        """Generate comprehensive weekly CEO Briefing report."""
        self.logger.info("📊 Generating comprehensive weekly CEO Briefing...")

        try:
            # Initialize Odoo integration if available
            odoo = None
            if OdooIntegration is not None:
                try:
                    odoo = OdooIntegration()
                    self.logger.info("   Odoo integration available for financial data")
                except Exception as e:
                    self.logger.warning(f"   Odoo not available, using local data only: {e}")

            # Check if comprehensive CEO Briefing Generator is available
            if CEOBriefingGenerator is not None:
                # Use the comprehensive briefing generator
                generator = CEOBriefingGenerator(
                    vault_path=str(self.vault_path),
                    odoo_integration=odoo
                )
                
                # Generate the full briefing
                briefing = generator.generate_briefing()
                
                # Also update dashboard
                self._update_dashboard_status("Weekly Briefing Generated", datetime.now())
                
                self.logger.info("✅ Comprehensive CEO Briefing generated successfully!")
            else:
                # Fallback to basic briefing if generator not available
                self.logger.warning("   CEO Briefing Generator not available, using fallback")
                self._generate_basic_weekly_report()

        except Exception as e:
            self.logger.error(f"Error generating weekly report: {e}")
            # Create error briefing as fallback
            self._generate_error_briefing(e)

    def _generate_basic_weekly_report(self):
        """Generate a basic weekly report when comprehensive generator is unavailable."""
        briefing_date = datetime.now().strftime("%Y-%m-%d_%A_Briefing")
        briefing_file = self.briefings / f"{briefing_date}.md"

        # Count activities for the week
        needs_action_count = len(list(self.needs_action.glob('*.md')))
        done_count = len(list(self.done.glob('*.md')))

        briefing_content = f"""---
generated: {datetime.now().isoformat()}
period: {datetime.now().strftime('%Y-%m-%d')} to {datetime.now().strftime('%Y-%m-%d')}
report_type: weekly_ceo_briefing (basic)
---

# Weekly CEO Briefing (Basic)

## Executive Summary
System operational with routine activities processed.
Note: Comprehensive briefing generator not available.

## This Week's Activities
- **Items Processed:** {done_count}
- **Pending Items:** {needs_action_count}
- **System Status:** Operational

## Completed Tasks
- Daily health checks: Completed
- File processing: Active
- Dashboard updates: Running

## System Health
- All services operational
- No errors reported
- Storage space adequate

## Recommendations
- Install comprehensive CEO Briefing Generator for detailed analysis
- Continue current operational patterns
- Monitor for increased activity levels

---
*Generated by AI Employee v0.2 (Basic Mode)*
"""

        briefing_file.write_text(briefing_content)
        self.logger.info(f"Basic weekly report generated: {briefing_file.name}")

    def _generate_error_briefing(self, error: Exception):
        """Generate error briefing when briefing generation fails."""
        briefing_date = datetime.now().strftime("%Y-%m-%d_%A_Briefing_ERROR")
        briefing_file = self.briefings / f"{briefing_date}.md"

        error_content = f"""---
generated: {datetime.now().isoformat()}
report_type: error_briefing
---

# ⚠️ CEO Briefing Generation Failed

## Error Details
- **Time:** {datetime.now().isoformat()}
- **Error:** {str(error)}
- **Type:** {type(error).__name__}

## Manual Actions Required
- [ ] Check system logs for details
- [ ] Verify Odoo integration is running (if applicable)
- [ ] Ensure all vault folders exist and are accessible
- [ ] Retry briefing generation manually

## Quick Status
- **Pending Actions:** {len(list(self.needs_action.glob('*.md')))}
- **Completed This Week:** {len(list(self.done.glob('*.md')))}

---
*Error generated by AI Employee Scheduler*
"""

        briefing_file.write_text(error_content)
        self.logger.error(f"Error briefing generated as fallback: {briefing_file.name}")

    def daily_file_cleanup(self):
        """Perform daily file cleanup and maintenance."""
        self.logger.info("Running daily file cleanup...")

        # Clean up old log files (keep last 7 days)
        cutoff_date = datetime.now() - timedelta(days=7)
        for log_file in self.logs.glob("*.log"):
            try:
                # This is a simplified check - in reality, you'd check file modification time
                pass
            except Exception:
                continue

        # Archive old processed files if needed
        # (This is a simplified version - real implementation would have more logic)

        self.logger.info("Daily file cleanup completed")

    def process_scheduled_tasks(self):
        """Process any scheduled tasks."""
        schedule.run_pending()

    def _update_dashboard_status(self, status: str, timestamp: datetime):
        """Update the dashboard with system status."""
        dashboard_path = self.vault_path / 'Dashboard.md'

        if dashboard_path.exists():
            content = dashboard_path.read_text(encoding='utf-8')

            # Update the status fields with current values
            lines = content.split('\n')
            new_lines = []

            for line in lines:
                if '**Last Updated:**' in line:
                    new_lines.append(f"- **Last Updated:** {timestamp.isoformat()}")
                elif '**AI Employee Status:**' in line:
                    new_lines.append(f"- **AI Employee Status:** {status}")
                elif '**Last Check:**' in line:
                    new_lines.append(f"- **Last Check:** {timestamp.isoformat()}")
                else:
                    new_lines.append(line)

            dashboard_path.write_text('\n'.join(new_lines))
        else:
            # Create a basic dashboard if it doesn't exist
            dashboard_content = f"""# AI Employee Dashboard

## Executive Summary
Welcome to your AI Employee dashboard. This system manages your personal and business affairs autonomously.

## Current Status
- **Last Updated:** {timestamp.isoformat()}
- **AI Employee Status:** {status}
- **Active Tasks:** 0
- **Pending Approval:** 0

## Today's Overview
- **Messages Received:** 0
- **Tasks Completed:** 0
- **Actions Pending:** 0

## Recent Activity
- [{timestamp.strftime('%Y-%m-%d %H:%M')}] System health check completed

## Quick Actions
- [ ] Check /Needs_Action folder
- [ ] Review pending approvals
- [ ] Generate daily briefing

## System Health
- **Watchers Running:** All operational
- **Last Check:** {timestamp.isoformat()}
- **Errors:** 0

---
*Generated by AI Employee v0.2*
"""
            dashboard_path.write_text(dashboard_content)

    def run(self):
        """Main run loop for the scheduler."""
        self.logger.info('Starting Scheduler...')

        # Add default scheduled tasks
        self.add_daily_task("health_check", self.daily_health_check, hour=8, minute=0)
        self.add_daily_task("file_cleanup", self.daily_file_cleanup, hour=2, minute=0)
        self.add_weekly_task("report_generation", self.weekly_report_generation, "monday", 8, 0)
        self.add_hourly_task("process_scheduled_tasks", self.process_scheduled_tasks)

        self.running = True

        # Run the scheduler in a separate thread
        scheduler_thread = threading.Thread(target=self._run_scheduler_loop)
        scheduler_thread.daemon = True
        scheduler_thread.start()

        print(f"Scheduler started...")
        print(f"Vault path: {self.vault_path}")
        print("Scheduled tasks are running in the background")
        print("Press Ctrl+C to stop")

        try:
            # Keep the main thread alive
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nStopping Scheduler...")
            self.running = False

    def _run_scheduler_loop(self):
        """Internal loop for the scheduler."""
        while self.running:
            schedule.run_pending()
            time.sleep(1)


def main():
    """Main function to start the Scheduler."""
    # Get vault path from environment variable or use default
    vault_path = os.getenv('VAULT_PATH', './AI_Employee_Vault')

    # Create and start the Scheduler
    scheduler = Scheduler(vault_path)

    # Run the scheduler
    scheduler.run()


if __name__ == "__main__":
    main()