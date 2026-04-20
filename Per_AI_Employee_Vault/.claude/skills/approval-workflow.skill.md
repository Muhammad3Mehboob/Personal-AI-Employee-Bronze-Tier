# Approval Workflow Skill

## Description
Implements human-in-the-loop approval workflow for sensitive actions. Part of the Silver tier requirement for approval workflow.

## Requirements
- File system read/write permissions
- Access to Company_Handbook.md for rules
- Notification system for approval requests

## Configuration
```yaml
name: approval-workflow
type: governance
triggers:
  - sensitive_action_required
  - approval_threshold_met
  - manual_approval_requested
```

## Inputs
- `action_details`: Details of the action requiring approval
- `approval_level`: Level of approval required (basic, financial, strategic)
- `approver_list`: List of authorized approvers
- `timeout_settings`: Time limits for approval responses

## Functionality
1. Identifies actions that require human approval
2. Creates approval request files in Pending_Approval folder
3. Routes requests to appropriate approval level
4. Tracks approval status and timelines
5. Executes actions after approval is granted
6. Blocks actions if approval is denied

## Approval Categories
- **Financial**: Payments, invoices, expenses over threshold
- **Communications**: Email sending, social media posts
- **Operations**: System changes, data access
- **Strategic**: Business decisions, partnerships

## Approval Process
1. **Detection**: Identify when approval is required
2. **Request Creation**: Create approval request in Pending_Approval folder
3. **Notification**: Notify appropriate approver
4. **Review**: Approver reviews request and decides
5. **Execution**: Execute action if approved
6. **Logging**: Log decision and execution results

## Company Handbook Integration
- References Company_Handbook.md for approval thresholds
- Follows rules defined for different types of actions
- Applies priority levels based on business impact

## Security Features
- Role-based approval levels
- Time limits for approval decisions
- Escalation procedures for delayed approvals
- Audit trail for all approval decisions

## Integration Points
- Monitors Needs_Action for items requiring approval
- Creates approval requests in Pending_Approval folder
- Moves approved items to appropriate execution queues
- Updates Dashboard.md with approval status
- Generates approval reports in Reports folder

## Output
- Approval request files in Pending_Approval folder
- Approval decision tracking
- Execution status updates
- Audit logs in Logs folder
- Summary reports in Briefings folder