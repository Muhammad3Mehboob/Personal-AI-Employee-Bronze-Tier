"""
CEO Briefing Generator for AI Employee

Generates comprehensive "Monday Morning CEO Briefings" by analyzing:
- Business goals and targets (Business_Goals.md)
- Completed tasks from the week (/Done folder)
- Pending items (/Needs_Action, /Pending_Approval)
- Financial data from Odoo (if available)
- System health and activity logs
- Subscription and cost patterns

This is the standout feature that transforms the AI from a reactive tool
into a proactive business partner.
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field


@dataclass
class BriefingMetrics:
    """Container for CEO Briefing metrics."""
    # Revenue
    total_revenue_week: float = 0.0
    revenue_mtd: float = 0.0
    revenue_target: float = 10000.0
    revenue_on_track: bool = True
    
    # Tasks
    tasks_completed_week: int = 0
    tasks_pending: int = 0
    tasks_approved: int = 0
    tasks_rejected: int = 0
    
    # Bottlenecks
    bottlenecks: List[Dict[str, Any]] = field(default_factory=list)
    
    # Financial
    unpaid_invoices: int = 0
    unpaid_invoice_amount: float = 0.0
    total_expenses_week: float = 0.0
    software_costs_month: float = 0.0
    
    # Social Media
    posts_created_week: int = 0
    posts_pending_approval: int = 0
    
    # Proactive suggestions
    suggestions: List[Dict[str, str]] = field(default_factory=list)
    
    # Upcoming deadlines
    upcoming_deadlines: List[Dict[str, Any]] = field(default_factory=list)
    
    # System health
    system_status: str = "Operational"
    errors_week: int = 0
    watchers_active: int = 0


class CEOBriefingGenerator:
    """
    Generates comprehensive Monday Morning CEO Briefings.
    
    Analyzes all aspects of the business - tasks, finances, social media,
    system health - and produces an actionable report with proactive suggestions.
    """
    
    def __init__(self, vault_path: str, odoo_integration=None):
        """
        Initialize the CEO Briefing Generator.
        
        Args:
            vault_path: Path to the Obsidian vault
            odoo_integration: Optional Odoo integration for financial data
        """
        self.vault_path = Path(vault_path)
        self.odoo = odoo_integration
        
        # Key directories
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.rejected = self.vault_path / 'Rejected'
        self.plans = self.vault_path / 'Plans'
        self.logs = self.vault_path / 'Logs'
        self.briefings = self.vault_path / 'Briefings'
        self.inbox = self.vault_path / 'Inbox'
        
        # Key files
        self.business_goals = self.vault_path / 'Business_Goals.md'
        self.company_handbook = self.vault_path / 'Company_Handbook.md'
        self.dashboard = self.vault_path / 'Dashboard.md'
        
        # Ensure directories exist
        self.briefings.mkdir(parents=True, exist_ok=True)
        
        # Setup logging - use direct logger configuration (works even after basicConfig is called)
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger('CEOBriefingGenerator')
        self.logger.setLevel(logging.INFO)
        # Clear existing handlers to avoid duplicates
        self.logger.handlers = []
        fh = logging.FileHandler(log_dir / f'ceo_briefing_{datetime.now().strftime("%Y%m%d")}.log', encoding='utf-8')
        fh.setLevel(logging.INFO)
        fh.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
        self.logger.addHandler(fh)
        ch = logging.StreamHandler(sys.stdout)
        ch.setLevel(logging.INFO)
        ch.setFormatter(logging.Formatter('%(message)s'))
        ch.encoding = 'utf-8'
        self.logger.addHandler(ch)
    
    def generate_briefing(self) -> str:
        """
        Generate a comprehensive Monday Morning CEO Briefing.
        
        Returns:
            The formatted briefing content as a string
        """
        self.logger.info("=" * 60)
        self.logger.info("📊 Starting CEO Briefing Generation")
        self.logger.info("=" * 60)
        
        # Calculate the week range (Monday to Sunday)
        today = datetime.now()
        week_start = today - timedelta(days=today.weekday())  # Last Monday
        week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Collect all metrics
        metrics = BriefingMetrics()
        
        self.logger.info("📈 Analyzing business goals...")
        self._analyze_business_goals(metrics)
        
        self.logger.info("✅ Analyzing completed tasks...")
        self._analyze_completed_tasks(metrics, week_start)
        
        self.logger.info("📋 Analyzing pending items...")
        self._analyze_pending_items(metrics)
        
        self.logger.info("⏱️ Identifying bottlenecks...")
        self._identify_bottlenecks(metrics, week_start)
        
        self.logger.info("💰 Analyzing financial data...")
        self._analyze_financials(metrics, week_start)
        
        self.logger.info("📱 Analyzing social media activity...")
        self._analyze_social_media(metrics, week_start)
        
        self.logger.info("💡 Generating proactive suggestions...")
        self._generate_proactive_suggestions(metrics)
        
        self.logger.info("📅 Checking upcoming deadlines...")
        self._check_upcoming_deadlines(metrics)
        
        self.logger.info("🏥 Checking system health...")
        self._check_system_health(metrics, week_start)
        
        # Generate the briefing document
        self.logger.info("📝 Generating briefing document...")
        briefing = self._format_briefing(metrics, week_start, today)
        
        # Save the briefing
        briefing_filename = f"{today.strftime('%Y-%m-%d')}_Monday_Briefing.md"
        briefing_path = self.briefings / briefing_filename
        briefing_path.write_text(briefing, encoding='utf-8')
        
        self.logger.info(f"✅ CEO Briefing saved to: {briefing_path}")
        self.logger.info("=" * 60)
        
        return briefing
    
    def _analyze_business_goals(self, metrics: BriefingMetrics):
        """Parse Business_Goals.md for targets and metrics."""
        if not self.business_goals.exists():
            self.logger.warning("Business_Goals.md not found, using defaults")
            return
        
        content = self.business_goals.read_text(encoding='utf-8')
        
        # Extract revenue target
        for line in content.split('\n'):
            if 'Monthly goal:' in line:
                try:
                    target = line.split('$')[1].replace(',', '').strip()
                    metrics.revenue_target = float(target)
                except (IndexError, ValueError):
                    pass
            elif 'Current MTD:' in line:
                try:
                    mtd = line.split('$')[1].replace(',', '').strip()
                    metrics.revenue_mtd = float(mtd)
                except (IndexError, ValueError):
                    pass
        
        # Check if revenue is on track
        if metrics.revenue_target > 0:
            days_in_month = 30
            current_day = datetime.now().day
            expected_progress = current_day / days_in_month
            actual_progress = metrics.revenue_mtd / metrics.revenue_target
            metrics.revenue_on_track = actual_progress >= expected_progress * 0.9  # 10% tolerance
        
        self.logger.info(f"   Revenue target: ${metrics.revenue_target:,.0f}/month")
        self.logger.info(f"   Current MTD: ${metrics.revenue_mtd:,.0f}")
        self.logger.info(f"   On track: {'Yes' if metrics.revenue_on_track else 'No'}")
    
    def _analyze_completed_tasks(self, metrics: BriefingMetrics, week_start: datetime):
        """Analyze tasks completed this week from /Done folder."""
        if not self.done.exists():
            self.logger.info("   No /Done folder found")
            return
        
        week_timestamp = week_start.timestamp()
        completed_this_week = []
        
        for file_path in self.done.iterdir():
            if not file_path.is_file():
                continue
            
            try:
                # Check modification time
                mtime = file_path.stat().st_mtime
                if mtime >= week_timestamp:
                    completed_this_week.append(file_path)
                    
                    # Read file to categorize
                    content = file_path.read_text(encoding='utf-8')
                    
                    # Check for revenue-related tasks
                    if any(kw in content.lower() for kw in ['invoice', 'payment', 'revenue', 'earned']):
                        # Try to extract amount
                        for line in content.split('\n'):
                            if '$' in line:
                                try:
                                    amount_str = line.split('$')[1].split()[0].replace(',', '')
                                    metrics.total_revenue_week += float(amount_str)
                                except (IndexError, ValueError):
                                    pass
            except Exception as e:
                self.logger.debug(f"   Error processing {file_path.name}: {e}")
        
        metrics.tasks_completed_week = len(completed_this_week)
        self.logger.info(f"   Tasks completed this week: {metrics.tasks_completed_week}")
        self.logger.info(f"   Revenue this week: ${metrics.total_revenue_week:,.2f}")
    
    def _analyze_pending_items(self, metrics: BriefingMetrics):
        """Analyze pending and blocked items."""
        # Count Needs_Action
        if self.needs_action.exists():
            metrics.tasks_pending = len(list(self.needs_action.glob('*.md')))
        
        # Count Pending_Approval
        if self.pending_approval.exists():
            metrics.tasks_approved = len(list(self.pending_approval.glob('*.md')))
        
        # Count Rejected
        if self.rejected.exists():
            metrics.tasks_rejected = len(list(self.rejected.glob('*.md')))
        
        self.logger.info(f"   Pending tasks: {metrics.tasks_pending}")
        self.logger.info(f"   Awaiting approval: {metrics.tasks_approved}")
        self.logger.info(f"   Rejected: {metrics.tasks_rejected}")
    
    def _identify_bottlenecks(self, metrics: BriefingMetrics, week_start: datetime):
        """
        Identify tasks that took longer than expected.
        
        Analyzes file timestamps to find items that sat in Needs_Action
        for too long before being completed.
        """
        if not self.done.exists():
            return
        
        week_timestamp = week_start.timestamp()
        
        for file_path in self.done.iterdir():
            if not file_path.is_file():
                continue
            
            try:
                mtime = file_path.stat().st_mtime
                
                # Check if completed this week
                if mtime < week_timestamp:
                    continue
                
                # Read file for timing information
                content = file_path.read_text(encoding='utf-8')
                
                # Look for timing markers in the file
                created_time = None
                completed_time = None
                
                for line in content.split('\n'):
                    if 'created:' in line.lower() or 'received:' in line.lower():
                        try:
                            # Try to parse ISO timestamp
                            ts = line.split(':', 1)[1].strip().strip('"\'')
                            if 'T' in ts:
                                created_time = datetime.fromisoformat(ts)
                        except (IndexError, ValueError):
                            pass
                
                completed_time = datetime.fromtimestamp(mtime)
                
                if created_time and completed_time:
                    duration = completed_time - created_time
                    hours = duration.total_seconds() / 3600
                    
                    # Flag if took more than 24 hours
                    if hours > 24:
                        metrics.bottlenecks.append({
                            'task': file_path.stem,
                            'expected_hours': 24,
                            'actual_hours': round(hours, 1),
                            'delay_hours': round(hours - 24, 1),
                        }
                        )
            except Exception as e:
                self.logger.debug(f"   Error analyzing bottleneck for {file_path.name}: {e}")
        
        self.logger.info(f"   Bottlenecks identified: {len(metrics.bottlenecks)}")
    
    def _analyze_financials(self, metrics: BriefingMetrics, week_start: datetime):
        """Analyze financial data from Odoo and local files."""
        # Try to get data from Odoo
        if self.odoo and self.odoo.uid:
            try:
                summary = self.odoo.get_financial_summary()
                metrics.unpaid_invoices = summary.get('unpaid_invoices_count', 0)
                
                # Try to get unpaid invoice amounts
                unpaid = self.odoo.get_unpaid_invoices()
                metrics.unpaid_invoice_amount = sum(
                    inv.get('amount_residual', 0) for inv in unpaid
                )
                
                self.logger.info(f"   Odoo data: {metrics.unpaid_invoices} unpaid invoices, "
                               f"${metrics.unpaid_invoice_amount:,.2f} outstanding")
            except Exception as e:
                self.logger.warning(f"   Could not fetch Odoo data: {e}")
        
        # Analyze local expense patterns from logs and Done folder
        self._analyze_local_expenses(metrics, week_start)
    
    def _analyze_local_expenses(self, metrics: BriefingMetrics, week_start: datetime):
        """Analyze expenses from local files and logs."""
        if not self.done.exists():
            return
        
        week_timestamp = week_start.timestamp()
        
        for file_path in self.done.iterdir():
            if not file_path.is_file():
                continue
            
            try:
                if file_path.stat().st_mtime < week_timestamp:
                    continue
                
                content = file_path.read_text(encoding='utf-8').lower()
                
                # Look for expense-related files
                if any(kw in content for kw in ['expense', 'cost', 'payment made', 'spent']):
                    # Try to extract amounts
                    for line in content.split('\n'):
                        if '$' in line:
                            try:
                                amount_str = line.split('$')[1].split()[0].replace(',', '')
                                metrics.total_expenses_week += float(amount_str)
                            except (IndexError, ValueError):
                                pass
            except Exception:
                pass
        
        # Analyze log files for error counts (costs money in API calls)
        if self.logs.exists():
            for log_file in self.logs.glob('*.log'):
                try:
                    if log_file.stat().st_mtime < week_timestamp:
                        continue
                    
                    content = log_file.read_text(encoding='utf-8')
                    error_count = content.lower().count('error')
                    metrics.errors_week += error_count
                except Exception:
                    pass
        
        self.logger.info(f"   Expenses this week: ${metrics.total_expenses_week:,.2f}")
        self.logger.info(f"   Errors logged: {metrics.errors_week}")
    
    def _analyze_social_media(self, metrics: BriefingMetrics, week_start: datetime):
        """Analyze social media activity from logs and Done folder."""
        if not self.done.exists():
            return
        
        week_timestamp = week_start.timestamp()
        
        for file_path in self.done.iterdir():
            if not file_path.is_file():
                continue
            
            try:
                if file_path.stat().st_mtime < week_timestamp:
                    continue
                
                content = file_path.read_text(encoding='utf-8').lower()
                
                # Count social media posts
                if any(platform in content for platform in ['facebook', 'instagram', 'twitter', 'linkedin', 'social']):
                    metrics.posts_created_week += 1
                
                # Count pending social media
                if 'approval' in content and any(platform in content for platform in ['facebook', 'instagram', 'twitter']):
                    metrics.posts_pending_approval += 1
            except Exception:
                pass
        
        # Check integration logs
        for log_pattern in ['instagram_*.log', 'twitter_*.log', 'facebook_*.log']:
            for log_file in self.vault_path.parent.glob(f'Logs/{log_pattern}'):
                try:
                    if log_file.stat().st_mtime >= week_timestamp:
                        content = log_file.read_text(encoding='utf-8')
                        posts = content.lower().count('post created')
                        metrics.posts_created_week += posts
                except Exception:
                    pass
        
        self.logger.info(f"   Social posts this week: {metrics.posts_created_week}")
        self.logger.info(f"   Posts pending approval: {metrics.posts_pending_approval}")
    
    def _generate_proactive_suggestions(self, metrics: BriefingMetrics):
        """
        Generate proactive suggestions based on analysis.
        
        This is the "smart consultant" aspect - identifying opportunities
        and issues before the human asks.
        """
        # Revenue suggestions
        if not metrics.revenue_on_track and metrics.revenue_target > 0:
            progress_pct = (metrics.revenue_mtd / metrics.revenue_target * 100) if metrics.revenue_target > 0 else 0
            metrics.suggestions.append({
                'type': 'revenue',
                'priority': 'HIGH',
                'title': 'Revenue Behind Target',
                'detail': f'Currently at {progress_pct:.1f}% of monthly target (${metrics.revenue_mtd:,.0f}/${metrics.revenue_target:,.0f}). '
                         f'Consider reaching out to pending clients or offering early-payment discounts.',
                'action': 'Review unpaid invoices and follow up with clients',
            }
            )
        
        # Unpaid invoice suggestions
        if metrics.unpaid_invoices > 0:
            metrics.suggestions.append({
                'type': 'finance',
                'priority': 'HIGH' if metrics.unpaid_invoice_amount > 1000 else 'MEDIUM',
                'title': f'{metrics.unpaid_invoices} Unpaid Invoice(s) Outstanding',
                'detail': f'Total outstanding: ${metrics.unpaid_invoice_amount:,.2f}. '
                         f'Some invoices may be overdue for payment.',
                'action': 'Send payment reminders or follow up with clients',
            }
            )
        
        # Bottleneck suggestions
        if metrics.bottlenecks:
            worst = max(metrics.bottlenecks, key=lambda b: b['delay_hours'])
            metrics.suggestions.append({
                'type': 'efficiency',
                'priority': 'MEDIUM',
                'title': 'Task Processing Delays Detected',
                'detail': f'"{worst["task"]}" took {worst["delay_hours"]:.1f} hours longer than expected. '
                         f'{len(metrics.bottlenecks)} task(s) experienced delays this week.',
                'action': 'Review task routing and approval workflow for bottlenecks',
            }
            )
        
        # Pending items suggestions
        if metrics.tasks_pending > 5:
            metrics.suggestions.append({
                'type': 'workflow',
                'priority': 'MEDIUM',
                'title': f'{metrics.tasks_pending} Items Pending Action',
                'detail': 'The Needs_Action queue is building up. Some items may need manual attention.',
                'action': 'Review and prioritize pending items, or let Ralph Wiggum loop process them',
            }
            )
        
        # Approval bottleneck
        if metrics.tasks_approved > 3:
            metrics.suggestions.append({
                'type': 'approval',
                'priority': 'MEDIUM',
                'title': f'{metrics.tasks_approved} Items Awaiting Your Approval',
                'detail': 'Several actions are blocked waiting for human approval.',
                'action': 'Check /Pending_Approval folder and approve/reject items',
            }
            )
        
        # Social media suggestions
        if metrics.posts_created_week == 0:
            metrics.suggestions.append({
                'type': 'marketing',
                'priority': 'LOW',
                'title': 'No Social Media Posts This Week',
                'detail': 'No social media content was created or posted this week. '
                         'This may impact brand visibility and lead generation.',
                'action': 'Create and schedule social media posts for this week',
            }
            )
        
        # Error rate suggestions
        if metrics.errors_week > 20:
            metrics.suggestions.append({
                'type': 'system',
                'priority': 'HIGH',
                'title': f'{metrics.errors_week} Errors Logged This Week',
                'detail': 'High error rate detected in system logs. This may indicate '
                         'configuration issues or failing integrations.',
                'action': 'Review log files and fix integration errors',
            }
            )
        
        # Expense monitoring
        if metrics.total_expenses_week > 1000:
            metrics.suggestions.append({
                'type': 'finance',
                'priority': 'MEDIUM',
                'title': 'High Weekly Expenses Detected',
                'detail': f'Expenses this week: ${metrics.total_expenses_week:,.2f}. '
                         f'This may impact monthly targets.',
                'action': 'Review expenses and identify any unnecessary spending',
            }
            )
        
        # Sort suggestions by priority
        priority_order = {'HIGH': 0, 'MEDIUM': 1, 'LOW': 2}
        metrics.suggestions.sort(key=lambda s: priority_order.get(s['priority'], 3))
        
        self.logger.info(f"   Proactive suggestions generated: {len(metrics.suggestions)}")
    
    def _check_upcoming_deadlines(self, metrics: BriefingMetrics):
        """Check Business_Goals.md for upcoming project deadlines."""
        if not self.business_goals.exists():
            return
        
        content = self.business_goals.read_text(encoding='utf-8')
        today = datetime.now()
        
        # Parse active projects
        in_active_projects = False
        for line in content.split('\n'):
            if 'Active Projects' in line:
                in_active_projects = True
                continue
            
            if in_active_projects and line.startswith('###') or line.startswith('##'):
                break
            
            if in_active_projects and line.strip().startswith(('1.', '2.', '3.', '4.', '5.')):
                # Parse project line: "1. Project Alpha - Due Feb 28 - Budget $2,000"
                try:
                    parts = line.split('-')
                    name = parts[0].strip().lstrip('1234567890. ')
                    
                    # Try to extract due date
                    for part in parts:
                        if 'due' in part.lower():
                            date_str = part.lower().replace('due', '').strip()
                            # Try to parse various date formats
                            due_date = self._parse_date(date_str)
                            if due_date:
                                days_until = (due_date - today).days
                                
                                if days_until < 0:
                                    status = 'OVERDUE'
                                elif days_until <= 7:
                                    status = 'This week'
                                elif days_until <= 14:
                                    status = 'Next week'
                                else:
                                    status = f'{days_until} days'
                                
                                # Extract budget if present
                                budget = 0
                                for part in parts:
                                    if '$' in part:
                                        try:
                                            budget = float(part.split('$')[1].replace(',', '').strip())
                                        except (IndexError, ValueError):
                                            pass
                                
                                metrics.upcoming_deadlines.append({
                                    'name': name,
                                    'due_date': due_date,
                                    'days_until': days_until,
                                    'status': status,
                                    'budget': budget,
                                }
                                )
                except Exception as e:
                    self.logger.debug(f"   Error parsing project line: {e}")
        
        self.logger.info(f"   Upcoming deadlines: {len(metrics.upcoming_deadlines)}")
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Try to parse a date string in various formats."""
        formats = [
            '%b %d',        # Feb 28
            '%B %d',        # February 28
            '%Y-%m-%d',     # 2026-02-28
            '%d %b %Y',     # 28 Feb 2026
            '%m/%d/%Y',     # 02/28/2026
        ]
        
        current_year = datetime.now().year
        
        for fmt in formats:
            try:
                parsed = datetime.strptime(date_str.strip(), fmt)
                # If no year in format, assume current year
                if parsed.year == 1900:
                    parsed = parsed.replace(year=current_year)
                return parsed
            except ValueError:
                continue
        
        return None
    
    def _check_system_health(self, metrics: BriefingMetrics, week_start: datetime):
        """Check overall system health and watcher status."""
        issues = []
        
        # Check if all required folders exist
        required_folders = [
            self.needs_action, self.done, self.pending_approval,
            self.plans, self.logs, self.briefings, self.inbox
        ]
        
        for folder in required_folders:
            if not folder.exists():
                issues.append(f'Missing folder: {folder.name}')
        
        # Check log files for critical errors
        if self.logs.exists():
            week_timestamp = week_start.timestamp()
            for log_file in self.logs.glob('*.log'):
                try:
                    if log_file.stat().st_mtime < week_timestamp:
                        continue
                    
                    content = log_file.read_text(encoding='utf-8')
                    if 'CRITICAL' in content:
                        issues.append(f'Critical errors in {log_file.name}')
                except Exception:
                    pass
        
        # Check state files for stuck processes
        state_file = self.vault_path / 'ralph_wiggum_state.json'
        if state_file.exists():
            try:
                state = json.loads(state_file.read_text())
                if state.get('status') == 'max_iterations_reached':
                    issues.append('Ralph Wiggum loop hit max iterations without completing task')
            except Exception:
                pass
        
        # Determine overall status
        if len(issues) == 0:
            metrics.system_status = 'Healthy'
        elif len(issues) <= 2:
            metrics.system_status = 'Minor Issues'
        else:
            metrics.system_status = 'Needs Attention'
        
        # Estimate watchers running (check for running processes or recent log activity)
        watchers = ['GmailWatcher', 'WhatsAppWatcher', 'FilesystemWatcher', 'LinkedInPoster']
        for watcher in watchers:
            log_pattern = f'*{watcher.lower().replace("watcher", "watcher")}*.log'
            if any(self.logs.glob(log_pattern)):
                metrics.watchers_active += 1
        
        self.logger.info(f"   System status: {metrics.system_status}")
        self.logger.info(f"   Issues found: {len(issues)}")
    
    def _format_briefing(self, metrics: BriefingMetrics, week_start: datetime, today: datetime) -> str:
        """Format the CEO Briefing as a Markdown document."""
        period_start = week_start.strftime('%Y-%m-%d')
        period_end = (week_start + timedelta(days=6)).strftime('%Y-%m-%d')
        
        # Determine revenue status emoji and text
        if metrics.revenue_on_track:
            revenue_status = "✅ On track"
        else:
            progress = (metrics.revenue_mtd / metrics.revenue_target * 100) if metrics.revenue_target > 0 else 0
            revenue_status = f"⚠️ Behind target ({progress:.1f}% of ${metrics.revenue_target:,.0f})"
        
        # Build the briefing
        briefing = f"""---
generated: {today.isoformat()}
period: {period_start} to {period_end}
report_type: weekly_ceo_briefing
---

# Monday Morning CEO Briefing

> **Period:** {period_start} to {period_end}  
> **Generated:** {today.strftime('%B %d, %Y at %I:%M %p')}  
> **System Status:** {metrics.system_status}

---

## Executive Summary

"""
        # Dynamic executive summary
        if metrics.tasks_completed_week > 0 and metrics.revenue_on_track:
            briefing += f"Strong week with **{metrics.tasks_completed_week} tasks completed** and revenue on track. "
        elif metrics.tasks_completed_week > 0:
            briefing += f"Productive week with **{metrics.tasks_completed_week} tasks completed**, though revenue needs attention. "
        else:
            briefing += "Quiet week - no tasks were completed. Review pending items and system health. "
        
        if metrics.bottlenecks:
            briefing += f"**{len(metrics.bottlenecks)} bottleneck(s)** identified that need process improvement. "
        
        if metrics.suggestions:
            high_priority = [s for s in metrics.suggestions if s['priority'] == 'HIGH']
            if high_priority:
                briefing += f"⚠️ **{len(high_priority)} high-priority action item(s)** require your attention."
        
        briefing += f"""

---

## Revenue Overview

| Metric | Value | Status |
|--------|-------|--------|
| Monthly Target | ${metrics.revenue_target:,.0f} | {'✅' if metrics.revenue_on_track else '⚠️'} |
| Current MTD | ${metrics.revenue_mtd:,.0f} | {revenue_status} |
| This Week | ${metrics.total_revenue_week:,.2f} | {'📈' if metrics.total_revenue_week > 0 else '📊'} |
| Expenses This Week | ${metrics.total_expenses_week:,.2f} | {'💰' if metrics.total_expenses_week > 0 else '✅'} |

---

## Completed Tasks This Week

**Total: {metrics.tasks_completed_week}**

"""
        # List completed tasks
        if self.done.exists():
            week_timestamp = week_start.timestamp()
            done_files = [
                f for f in self.done.iterdir()
                if f.is_file() and f.stat().st_mtime >= week_timestamp and f.suffix == '.md'
            ]
            
            if done_files:
                briefing += "| Task | Status | Notes |\n"
                briefing += "|------|--------|-------|\n"
                
                for f in sorted(done_files, key=lambda x: x.stat().st_mtime, reverse=True)[:15]:
                    # Try to extract meaningful info
                    content = f.read_text(encoding='utf-8')
                    notes = ""
                    if 'invoice' in content.lower():
                        notes = "💰 Financial"
                    elif 'email' in content.lower():
                        notes = "📧 Communication"
                    elif any(p in content.lower() for p in ['facebook', 'instagram', 'twitter', 'linkedin']):
                        notes = "📱 Social Media"
                    elif 'approval' in content.lower():
                        notes = "✅ Approved"
                    
                    briefing += f"| {f.stem.replace('_', ' ').title()} | ✅ Done | {notes} |\n"
                
                if len(done_files) > 15:
                    briefing += f"\n*... and {len(done_files) - 15} more tasks*\n"
            else:
                briefing += "*No tasks completed this week.*\n"
        
        briefing += f"""

---

## Bottlenecks & Delays

"""
        if metrics.bottlenecks:
            briefing += "| Task | Expected | Actual | Delay |\n"
            briefing += "|------|----------|--------|-------|\n"
            
            for b in sorted(metrics.bottlenecks, key=lambda x: x['delay_hours'], reverse=True):
                briefing += (
                    f"| {b['task'].replace('_', ' ').title()} "
                    f"| {b['expected_hours']:.0f}h "
                    f"| {b['actual_hours']:.1f}h "
                    f"| ⚠️ +{b['delay_hours']:.1f}h |\n"
                )
            
            briefing += f"\n**Root cause:** Tasks are spending too long in processing or approval queues.\n"
        else:
            briefing += "✅ No significant bottlenecks detected this week.\n"
        
        briefing += f"""

---

## Pending Items

| Category | Count | Action Needed |
|----------|-------|---------------|
| Needs Action | {metrics.tasks_pending} | {'⚠️ Review queue' if metrics.tasks_pending > 5 else '✅ Normal'} |
| Awaiting Approval | {metrics.tasks_approved} | {'🔔 Your action required' if metrics.tasks_approved > 0 else '✅ Clear'} |
| Rejected | {metrics.tasks_rejected} | {'📋 Review rejections' if metrics.tasks_rejected > 0 else '✅ None'} |

---

## Financial Status

"""
        if metrics.unpaid_invoices > 0:
            briefing += f"""### Outstanding Invoices
- **Unpaid Invoices:** {metrics.unpaid_invoices}
- **Total Outstanding:** ${metrics.unpaid_invoice_amount:,.2f}
- **Recommendation:** {'🔴 Follow up immediately' if metrics.unpaid_invoice_amount > 2000 else '🟡 Send reminders'}

"""
        else:
            briefing += "✅ No outstanding invoices.\n\n"
        
        briefing += f"""---

## Social Media Activity

| Platform | Posts This Week | Status |
|----------|----------------|--------|
| All Platforms | {metrics.posts_created_week} | {'✅ Active' if metrics.posts_created_week > 0 else '🟡 No activity'} |
| Pending Approval | {metrics.posts_pending_approval} | {'🔔 Awaiting review' if metrics.posts_pending_approval > 0 else '✅ Clear'} |

---

## Proactive Suggestions

"""
        if metrics.suggestions:
            for i, suggestion in enumerate(metrics.suggestions, 1):
                priority_icon = {'HIGH': '🔴', 'MEDIUM': '🟡', 'LOW': '🟢'}.get(suggestion['priority'], '⚪')
                briefing += f"""### {i}. {priority_icon} {suggestion['title']}
**Priority:** {suggestion['priority']}  
**Details:** {suggestion['detail']}  
**Action:** {suggestion['action']}  

"""
        else:
            briefing += "✅ No proactive suggestions at this time. Operations running smoothly.\n"
        
        briefing += f"""---

## Upcoming Deadlines

"""
        if metrics.upcoming_deadlines:
            briefing += "| Project | Due Date | Days Left | Budget | Status |\n"
            briefing += "|---------|----------|-----------|--------|--------|\n"
            
            for d in sorted(metrics.upcoming_deadlines, key=lambda x: x['days_until']):
                status_icon = '🔴 OVERDUE' if 'OVERDUE' in d['status'] else \
                             '🟡' if 'week' in d['status'].lower() else '🟢'
                briefing += (
                    f"| {d['name']} "
                    f"| {d['due_date'].strftime('%b %d, %Y')} "
                    f"| {d['days_until']} days "
                    f"| ${d['budget']:,.0f} "
                    f"| {status_icon} {d['status']} |\n"
                )
        else:
            briefing += "📅 No upcoming deadlines found in Business_Goals.md.\n"
        
        briefing += f"""
---

## System Health

| Component | Status |
|-----------|--------|
| Overall System | {metrics.system_status} |
| Active Watchers | {metrics.watchers_active} detected |
| Errors This Week | {metrics.errors_week} |
| Ralph Wiggum Loop | {'✅ Running' if (self.vault_path / 'ralph_wiggum_state.json').exists() else '⚪ Not configured'} |

"""
        # Add health issues if any
        if metrics.system_status != 'Healthy':
            briefing += "⚠️ System has minor issues. Check Logs folder for details.\n\n"
        
        briefing += f"""---

## Recommended Actions for This Week

"""
        # Generate prioritized action list
        actions = []
        
        if metrics.tasks_pending > 0:
            actions.append(f"📋 Process {metrics.tasks_pending} pending item(s) in /Needs_Action folder")
        
        if metrics.tasks_approved > 0:
            actions.append(f"🔔 Review and approve/reject {metrics.tasks_approved} item(s) in /Pending_Approval")
        
        if metrics.unpaid_invoices > 0:
            actions.append(f"💰 Follow up on {metrics.unpaid_invoices} unpaid invoice(s) (${metrics.unpaid_invoice_amount:,.2f})")
        
        if not metrics.revenue_on_track:
            actions.append("📈 Focus on revenue-generating activities to hit monthly target")
        
        if metrics.posts_created_week == 0:
            actions.append("📱 Create and schedule social media content for this week")
        
        if metrics.bottlenecks:
            actions.append("⏱️ Review bottleneck causes and optimize task processing workflow")
        
        if metrics.errors_week > 20:
            actions.append("🔧 Investigate and fix system errors (check Logs folder)")
        
        if not actions:
            actions.append("✅ All clear! System is running smoothly. Continue monitoring.")
        
        for i, action in enumerate(actions, 1):
            briefing += f"{i}. {action}\n"
        
        briefing += f"""

---

## Key Metrics Dashboard

| Metric | Target | Current | Status |
|--------|--------|---------|--------|
| Client Response Time | < 24h | *See logs* | {'🟡 Check logs' if metrics.bottlenecks else '✅'} |
| Invoice Payment Rate | > 90% | *See Odoo* | {'🟡' if metrics.unpaid_invoices > 0 else '✅'} |
| Software Costs/Month | < $500 | *Track manually* | ✅ Review subscriptions |
| Task Completion Rate | Daily | {metrics.tasks_completed_week}/week | {'✅' if metrics.tasks_completed_week > 5 else '🟡'} |

---

*Generated by AI Employee v1.0 - Ralph Wiggum Autonomous System*  
*Next briefing scheduled for: {(today + timedelta(days=7)).strftime('%B %d, %Y')}*
"""
        
        return briefing
    
    def generate_quick_briefing(self) -> str:
        """
        Generate a quick daily briefing (lighter than full weekly briefing).
        
        Returns:
            Short briefing content
        """
        metrics = BriefingMetrics()
        today = datetime.now()
        today_start = today.replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Quick metrics
        if self.needs_action.exists():
            metrics.tasks_pending = len(list(self.needs_action.glob('*.md')))
        if self.pending_approval.exists():
            metrics.tasks_approved = len(list(self.pending_approval.glob('*.md')))
        if self.done.exists():
            metrics.tasks_completed_week = len([
                f for f in self.done.iterdir()
                if f.is_file() and f.stat().st_mtime >= today_start.timestamp()
            ])
        
        briefing = f"""# Daily Check-in - {today.strftime('%B %d, %Y')}

## Quick Status
- **Tasks Pending:** {metrics.tasks_pending}
- **Awaiting Approval:** {metrics.tasks_approved}
- **Completed Today:** {metrics.tasks_completed_week}

## Action Items
"""
        if metrics.tasks_pending > 0:
            briefing += f"- [ ] Process {metrics.tasks_pending} pending task(s) in /Needs_Action\n"
        if metrics.tasks_approved > 0:
            briefing += f"- [ ] Review {metrics.tasks_approved} approval request(s) in /Pending_Approval\n"
        if metrics.tasks_pending == 0 and metrics.tasks_approved == 0:
            briefing += "- ✅ All clear! No immediate actions needed.\n"
        
        return briefing


def main():
    """CLI entry point for CEO Briefing generation."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Generate Monday Morning CEO Briefing for AI Employee'
    )
    parser.add_argument(
        '--vault',
        type=str,
        default='./AI_Employee_Vault',
        help='Path to the Obsidian vault (default: ./AI_Employee_Vault)'
    )
    parser.add_argument(
        '--quick',
        action='store_true',
        help='Generate quick daily briefing instead of full weekly briefing'
    )
    
    args = parser.parse_args()
    
    generator = CEOBriefingGenerator(vault_path=args.vault)
    
    if args.quick:
        briefing = generator.generate_quick_briefing()
    else:
        briefing = generator.generate_briefing()
    
    print("\n" + briefing)


if __name__ == '__main__':
    main()
