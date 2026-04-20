"""
Ralph Wiggum Stop Hook Plugin for Claude Code

This plugin intercepts Claude's exit and keeps it working until tasks are complete.
It follows the "Ralph Wiggum pattern" described in the Personal AI Employee Hackathon.

How it works:
1. Orchestrator creates a state file with the task prompt
2. Claude works on the task
3. Claude tries to exit
4. Stop hook checks: Is the task file in /Done?
5. YES -> Allow exit (task complete)
6. NO -> Block exit, re-inject prompt, loop continues
7. Repeat until complete or max iterations reached

Usage:
    /ralph-loop "Process all files in /Needs_Action, move to /Done when complete" \
        --completion-promise "TASK_COMPLETE" \
        --max-iterations 10

Reference: https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum
"""

import os
import sys
import json
import time
import argparse
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any


class RalphWiggumHook:
    """
    Stop hook that keeps Claude Code working until tasks are genuinely complete.
    
    This implements the autonomy pattern where Claude iterates on multi-step
    tasks without requiring manual re-prompting after each attempt.
    """

    def __init__(
        self,
        vault_path: str,
        task_prompt: str,
        completion_promise: str = "TASK_COMPLETE",
        max_iterations: int = 10,
        state_file_path: Optional[str] = None,
    ):
        """
        Initialize the Ralph Wiggum Stop Hook.
        
        Args:
            vault_path: Path to the Obsidian vault root
            task_prompt: The task description Claude needs to complete
            completion_promise: String Claude must output to signal completion
            max_iterations: Maximum number of retry attempts
            state_file_path: Optional path to track loop state
        """
        self.vault_path = Path(vault_path)
        self.task_prompt = task_prompt
        self.completion_promise = completion_promise
        self.max_iterations = max_iterations
        self.current_iteration = 0
        
        # Key directories
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.plans = self.vault_path / 'Plans'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        
        # State management
        self.state_file = Path(state_file_path) if state_file_path else (
            self.vault_path / 'ralph_wiggum_state.json'
        )
        
        # Setup logging
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger('RalphWiggumHook')
        self.logger.setLevel(logging.INFO)
        
        # File handler
        fh = logging.FileHandler(
            log_dir / f'ralph_wiggum_{datetime.now().strftime("%Y%m%d")}.log'
        )
        fh.setLevel(logging.INFO)
        
        # Console handler
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        fh.setFormatter(formatter)
        ch.setFormatter(formatter)
        
        self.logger.addHandler(fh)
        self.logger.addHandler(ch)
        
        # Initialize state
        self._initialize_state()
        
    def _initialize_state(self):
        """Create or load the state file for tracking loop progress."""
        if self.state_file.exists():
            try:
                state = json.loads(self.state_file.read_text())
                self.current_iteration = state.get('current_iteration', 0)
                self.logger.info(f"Resumed Ralph Wiggum loop at iteration {self.current_iteration}")
            except (json.JSONDecodeError, KeyError) as e:
                self.logger.warning(f"Corrupted state file, starting fresh: {e}")
                self._write_state()
        else:
            self._write_state()
    
    def _write_state(self):
        """Write current state to the state file."""
        state = {
            'task_prompt': self.task_prompt,
            'current_iteration': self.current_iteration,
            'max_iterations': self.max_iterations,
            'completion_promise': self.completion_promise,
            'started_at': datetime.now().isoformat(),
            'last_check': datetime.now().isoformat(),
            'status': 'running',
        }
        self.state_file.write_text(json.dumps(state, indent=2))
    
    def check_task_completion(self) -> bool:
        """
        Check if the task has been genuinely completed.
        
        Uses multiple signals to determine completion:
        1. Completion promise in recent Claude output
        2. Files moved from Needs_Action to Done
        3. No remaining items in Needs_Action (if task was to process all)
        4. Plan files marked as complete
        
        Returns:
            True if task appears complete, False otherwise
        """
        self.logger.info(
            f"Checking task completion (iteration {self.current_iteration}/{self.max_iterations})"
        )
        
        # Check 1: Look for completion promise marker
        if self._check_completion_promise():
            self.logger.info("Completion promise detected!")
            return True
        
        # Check 2: Verify files were actually moved to Done
        if self._check_file_movement():
            self.logger.info("File movement to Done detected!")
            return True
        
        # Check 3: Check if Needs_Action is empty (task was to process all)
        if self._check_needs_action_empty():
            self.logger.info("Needs_Action folder is empty - all tasks processed!")
            return True
        
        # Check 4: Look for completed plan files
        if self._check_plans_completed():
            self.logger.info("Plans marked as complete!")
            return True
        
        self.logger.info("Task not yet complete - continuing loop")
        return False
    
    def _check_completion_promise(self) -> bool:
        """
        Check if the completion promise appears in recent output.
        
        In practice, this would check Claude's stdout/stderr or a log file.
        For the file-based implementation, we check for a promise file.
        """
        promise_file = self.vault_path / 'ralph_promise.txt'
        if promise_file.exists():
            content = promise_file.read_text().strip()
            if self.completion_promise in content:
                # Clean up promise file
                promise_file.unlink()
                return True
        return False
    
    def _check_file_movement(self) -> bool:
        """
        Check if files have been moved from Needs_Action to Done.
        
        This is the most reliable signal - Claude should move task files
        to Done when genuinely complete.
        """
        if not self.done.exists():
            return False
        
        # Check for recently modified files in Done (within last 5 minutes)
        five_minutes_ago = time.time() - 300
        recent_done_files = [
            f for f in self.done.iterdir()
            if f.is_file() and f.stat().st_mtime > five_minutes_ago
        ]
        
        # If files were recently moved to Done, task is progressing/completed
        if len(recent_done_files) > 0:
            self.logger.info(f"Found {len(recent_done_files)} recently completed files")
            return True
        
        return False
    
    def _check_needs_action_empty(self) -> bool:
        """
        Check if Needs_Action folder is empty.
        
        If the task was to process all items and the folder is now empty,
        Claude has done its job.
        """
        if not self.needs_action.exists():
            return True
        
        action_files = list(self.needs_action.glob('*.md'))
        return len(action_files) == 0
    
    def _check_plans_completed(self) -> bool:
        """
        Check if any plan files have been marked as complete.
        """
        if not self.plans.exists():
            return False
        
        for plan_file in self.plans.glob('*.md'):
            content = plan_file.read_text()
            if 'status: complete' in content.lower() or 'status: done' in content.lower():
                return True
        
        return False
    
    def should_continue(self) -> bool:
        """
        Determine if the Ralph Wiggum loop should continue.
        
        Returns:
            True if Claude should keep working, False if it can exit
        """
        # Check max iterations
        if self.current_iteration >= self.max_iterations:
            self.logger.warning(
                f"Max iterations ({self.max_iterations}) reached. Forcing exit."
            )
            self._update_state('max_iterations_reached')
            return False
        
        # Check if task is complete
        if self.check_task_completion():
            self.logger.info("Task verified as complete!")
            self._update_state('task_complete')
            return False
        
        # Increment iteration counter
        self.current_iteration += 1
        self._update_state('continuing')
        
        return True
    
    def _update_state(self, status: str):
        """Update state file with current status."""
        state = {
            'task_prompt': self.task_prompt,
            'current_iteration': self.current_iteration,
            'max_iterations': self.max_iterations,
            'completion_promise': self.completion_promise,
            'started_at': datetime.now().isoformat(),
            'last_check': datetime.now().isoformat(),
            'status': status,
        }
        self.state_file.write_text(json.dumps(state, indent=2))
    
    def get_retry_prompt(self) -> str:
        """
        Generate the prompt to re-inject when Claude tries to exit early.
        
        This reminds Claude of its task and encourages it to continue working.
        """
        return f"""
⚠️ RALPH WIGGUM LOOP: Task not verified as complete (iteration {self.current_iteration}/{self.max_iterations}).

Your original task was:
"{self.task_prompt}"

IMPORTANT: You attempted to exit, but the system verified that the task is NOT yet complete.
The Stop hook has blocked your exit. You must continue working.

What you need to do:
1. Review what still needs to be done
2. Take the next action to progress the task
3. When you're genuinely finished, ensure:
   - Task files are moved to /Done folder
   - OR output "{self.completion_promise}" 
   - OR mark your plan file as "status: complete"

Do NOT try to exit again. Continue working until the task is truly complete.

Current progress: Iteration {self.current_iteration} of {self.max_iterations}
"""
    
    def run_loop(self):
        """
        Run the Ralph Wiggum loop.
        
        This is the main entry point. It will:
        1. Execute the task
        2. Check if complete
        3. If not, re-inject and continue
        4. Repeat until done or max iterations
        """
        self.logger.info(f"Starting Ralph Wiggum loop for task: {self.task_prompt}")
        self.logger.info(f"Max iterations: {self.max_iterations}")
        self.logger.info(f"Completion promise: {self.completion_promise}")
        
        print(f"\n{'='*60}")
        print(f"🔄 RALPH WIGGUM LOOP STARTED")
        print(f"📋 Task: {self.task_prompt}")
        print(f"🔢 Max iterations: {self.max_iterations}")
        print(f"✅ Completion signal: {self.completion_promise}")
        print(f"{'='*60}\n")
        
        while self.should_continue():
            # This is where Claude would be re-prompted
            # In the Stop hook implementation, the hook returns
            # the retry prompt back to Claude
            
            retry_prompt = self.get_retry_prompt()
            print(f"\n{retry_prompt}\n")
            
            # In a real Stop hook, this would feed back into Claude
            # For now, we log and wait for next invocation
            self.logger.info("Waiting for Claude to continue working...")
            
            # Small delay to prevent tight loop
            time.sleep(1)
        
        # Final status
        state = json.loads(self.state_file.read_text())
        print(f"\n{'='*60}")
        if state['status'] == 'task_complete':
            print("✅ TASK COMPLETE - Ralph Wiggum loop finished successfully!")
        else:
            print(f"⏹️  LOOP ENDED - Status: {state['status']}")
        print(f"📊 Iterations used: {self.current_iteration}")
        print(f"{'='*60}\n")


def create_ralph_loop_plugin():
    """
    Create the Ralph Wiggum plugin for Claude Code's plugin system.
    
    This function generates the plugin configuration that Claude Code needs
    to recognize and use the Ralph Wiggum Stop hook.
    """
    plugin_config = {
        'name': 'ralph-wiggum',
        'version': '1.0.0',
        'description': 'Autonomous task completion loop - keeps Claude working until done',
        'hooks': {
            'stop': {
                'enabled': True,
                'script': 'ralph_wiggum_stop_hook.py',
                'description': 'Intercepts exit and checks if task is truly complete',
            }
        },
        'commands': {
            'ralph-loop': {
                'description': 'Start a Ralph Wiggum autonomous work loop',
                'usage': '/ralph-loop "task description" [--max-iterations N] [--completion-promise TEXT]',
                'handler': 'ralph_wiggum_stop_hook.py',
            }
        }
    }
    return plugin_config


def main():
    """CLI entry point for the Ralph Wiggum Stop Hook."""
    parser = argparse.ArgumentParser(
        description='Ralph Wiggum Stop Hook - Keep Claude working until tasks are complete',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage - process Needs_Action folder
  python ralph_wiggum_stop_hook.py "Process all files in /Needs_Action" \\
      --vault ./AI_Employee_Vault \\
      --max-iterations 10

  # With custom completion promise
  python ralph_wiggum_stop_hook.py "Generate weekly CEO briefing" \\
      --vault ./AI_Employee_Vault \\
      --completion-promise "BRIEFING_COMPLETE" \\
      --max-iterations 5

  # Resume from existing state
  python ralph_wiggum_stop_hook.py "Continue processing" \\
      --vault ./AI_Employee_Vault \\
      --state-file ./AI_Employee_Vault/ralph_wiggum_state.json
        """
    )
    
    parser.add_argument(
        'task_prompt',
        type=str,
        help='The task description Claude needs to complete'
    )
    parser.add_argument(
        '--vault',
        type=str,
        default='./AI_Employee_Vault',
        help='Path to the Obsidian vault (default: ./AI_Employee_Vault)'
    )
    parser.add_argument(
        '--completion-promise',
        type=str,
        default='TASK_COMPLETE',
        help='String Claude must output to signal completion (default: TASK_COMPLETE)'
    )
    parser.add_argument(
        '--max-iterations',
        type=int,
        default=10,
        help='Maximum number of retry attempts (default: 10)'
    )
    parser.add_argument(
        '--state-file',
        type=str,
        default=None,
        help='Path to state file for resuming (default: vault/ralph_wiggum_state.json)'
    )
    
    args = parser.parse_args()
    
    # Create and run the hook
    hook = RalphWiggumHook(
        vault_path=args.vault,
        task_prompt=args.task_prompt,
        completion_promise=args.completion_promise,
        max_iterations=args.max_iterations,
        state_file_path=args.state_file,
    )
    
    hook.run_loop()


if __name__ == '__main__':
    main()
