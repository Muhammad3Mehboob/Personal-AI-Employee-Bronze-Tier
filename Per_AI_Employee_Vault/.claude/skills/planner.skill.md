# Planner Skill

## Description
Implements Claude reasoning loop that creates Plan.md files for complex tasks. Part of the Silver tier requirement for Claude reasoning loop functionality.

## Requirements
- Claude Code access
- File system read/write permissions
- Access to Company_Handbook.md for rules

## Configuration
```yaml
name: planner
type: reasoning
triggers:
  - complex_task_detected
  - multi_step_process_required
  - strategic_planning_needed
```

## Inputs
- `task_description`: Description of the task to plan
- `constraints`: Constraints and limitations for the plan
- `resources`: Available resources for task execution
- `timeline`: Timeline requirements for completion

## Functionality
1. Analyzes complex tasks that require multiple steps
2. Creates detailed Plan.md files with step-by-step instructions
3. Breaks down complex tasks into manageable sub-tasks
4. Assigns priorities and deadlines to each step
5. Identifies potential roadblocks and mitigation strategies
6. Integrates with approval workflow for sensitive plans

## Planning Process
1. **Task Analysis**: Decompose complex tasks into smaller components
2. **Resource Assessment**: Evaluate available resources and constraints
3. **Step Sequencing**: Order steps logically with dependencies
4. **Timeline Estimation**: Estimate time for each step
5. **Risk Assessment**: Identify potential issues and mitigation
6. **Approval Check**: Route sensitive plans for human approval

## Plan Structure
Each Plan.md file includes:
- Task objective and success criteria
- Step-by-step action items with checklists
- Required resources and dependencies
- Timeline and deadlines
- Potential obstacles and solutions
- Approval requirements

## Integration Points
- Reads from Needs_Action for complex tasks
- Creates Plan.md files in Plans folder
- Updates Dashboard.md with plan status
- Routes to Pending_Approval for sensitive plans

## Output
- Plan.md files with detailed step-by-step instructions
- Checklists for tracking progress
- Timeline estimates for completion
- Risk assessments and mitigation strategies