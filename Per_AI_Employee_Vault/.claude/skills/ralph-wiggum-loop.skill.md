---
name: ralph-wiggum-loop
description: |
  Keeps Claude Code working autonomously on multi-step tasks until they are genuinely complete.
  Uses a Stop hook pattern to intercept Claude's exit attempts, verify task completion, 
  and re-inject the prompt if work remains unfinished.
version: 1.0.0
---

# Ralph Wiggum Autonomous Task Loop

## Overview

The Ralph Wiggum pattern solves the "lazy agent" problem by keeping Claude Code iterating 
until a multi-step task is truly complete. Without this pattern, Claude might exit after a 
partial attempt, requiring manual re-prompting.

## How It Works

```
1. Orchestrator creates state file with task prompt
2. Claude works on the task
3. Claude tries to exit (says "I'm done" or attempts to stop)
4. Stop hook intercepts the exit
5. Hook checks: Is the task file in /Done? Did Claude output the completion promise?
6. If YES -> Allow exit (task verified complete)
7. If NO -> Block exit, re-inject prompt with progress info, Claude continues working
8. Loop repeats until task is done OR max iterations reached
```

## Completion Detection

The system uses multiple signals to verify genuine task completion:

| Signal | Description | Reliability |
|--------|-------------|-------------|
| **Completion Promise** | Claude outputs `<promise>TASK_COMPLETE</promise>` | High |
| **File Movement** | Task files moved from `/Needs_Action` to `/Done` | Highest |
| **Empty Queue** | `/Needs_Action` folder is empty (if task was to process all) | Medium |
| **Plan Status** | Plan files marked as `status: complete` | High |

## Usage

### Basic Usage

```bash
# Start a Ralph loop to process all pending tasks
python .claude/plugins/ralph-wiggum/ralph_wiggum_stop_hook.py \
    "Process all files in /Needs_Action, move each to /Done when complete" \
    --vault ./AI_Employee_Vault \
    --max-iterations 10
```

### With Custom Completion Promise

```bash
# Generate a CEO briefing with custom signal
python .claude/plugins/ralph-wiggum/ralph_wiggum_stop_hook.py \
    "Generate the weekly CEO Briefing with revenue analysis, bottlenecks, and proactive suggestions" \
    --vault ./AI_Employee_Vault \
    --completion-promise "BRIEFING_COMPLETE" \
    --max-iterations 5
```

### From Claude Code Prompt

When using Claude Code interactively, tell it to use the Ralph pattern:

```
Process all items in /Needs_Action. Use the Ralph Wiggum loop - keep working until 
every item has been moved to /Done. Output TASK_COMPLETE when genuinely finished.
```

## Integration with Orchestrator

The orchestrator can invoke the Ralph Wiggum loop programmatically:

```python
from pathlib import Path
import subprocess

def process_with_ralph_loop(vault_path: str, task: str):
    """Process a task using Ralph Wiggum autonomous loop."""
    result = subprocess.run([
        'python',
        '.claude/plugins/ralph-wiggum/ralph_wiggum_stop_hook.py',
        task,
        '--vault', vault_path,
        '--max-iterations', '10',
        '--completion-promise', 'TASK_COMPLETE',
    ], capture_output=True, text=True)
    return result
```

## State File Format

The loop maintains state in `ralph_wiggum_state.json`:

```json
{
  "task_prompt": "Process all files in /Needs_Action",
  "current_iteration": 3,
  "max_iterations": 10,
  "completion_promise": "TASK_COMPLETE",
  "started_at": "2026-04-05T08:00:00",
  "last_check": "2026-04-05T08:05:00",
  "status": "running"
}
```

## Best Practices

1. **Set appropriate max_iterations**: Don't set too high - 5-10 is usually enough
2. **Use file movement as completion signal**: Most reliable - have Claude move files to /Done
3. **Monitor the state file**: Check progress without interrupting the loop
4. **Review logs**: Check `Logs/ralph_wiggum_*.log` for loop activity
5. **Combine with approval workflow**: Sensitive actions should still require human approval

## When NOT to Use Ralph Wiggum

- Single-step tasks (just do them directly)
- Tasks that require human input/approval mid-process
- Tasks where Claude needs external data it can't access
- Emergency situations where you need Claude to stop immediately

## Troubleshooting

### Loop won't terminate
- Check if Claude is actually making progress (files moving to /Done)
- Verify the task is achievable (Claude has access to required tools/data)
- Increase max_iterations if the task genuinely needs more attempts

### Loop terminates too early
- Check the state file for the termination reason
- Verify `/Done` folder isn't being populated incorrectly
- Ensure Claude knows about the completion promise requirement

### State file corruption
- Delete `ralph_wiggum_state.json` and restart the loop
- Check logs for error details

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    RALPH WIGGUM LOOP                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │  Task Prompt │───▶│  Claude Code │───▶│  Stop Hook   │  │
│  │  (from Orch) │    │  (working)   │    │  (checking)  │  │
│  └──────────────┘    └──────────────┘    └──────┬───────┘  │
│                                                  │          │
│                                    ┌─────────────┴─────┐    │
│                                    │  Task Complete?   │    │
│                                    └────┬────────┬─────┘    │
│                                         │        │          │
│                                    YES  │        │  NO      │
│                                         ▼        ▼          │
│                                    ┌──────┐  ┌──────────┐  │
│                                    │Allow │  │  Block   │  │
│                                    │Exit  │  │  Exit    │  │
│                                    └──────┘  │Re-prompt │  │
│                                              └────┬─────┘  │
│                                                   │        │
│                                                   ▼        │
│                                             ┌──────────┐  │
│                                             │Continue  │  │
│                                             │Working   │  │
│                                             └──────────┘  │
└─────────────────────────────────────────────────────────────┘
```
