# Odoo Integration Skill

## Description
Enables the AI Employee to interact with Odoo ERP system for accounting, customer management, invoicing, and financial reporting.

## Capabilities
- Create and manage customers in Odoo
- Generate and manage invoices
- Retrieve financial summaries and reports
- Track expenses and payments
- Generate CEO briefings with financial insights
- Manage accounting workflows

## Usage Examples
```
- "Create a new customer in Odoo for John Smith"
- "Generate an invoice for customer ABC Corp"
- "Create this week's CEO briefing with financial data"
- "Get a summary of unpaid invoices"
- "Record an expense for office supplies"
- "Generate financial report for Q1"
```

## Parameters
- `customer_info`: Information for creating/updating customers
- `invoice_details`: Details for creating invoices (customer, items, amounts)
- `report_period`: Time period for financial reports (daily, weekly, monthly, quarterly)
- `expense_info`: Details for recording expenses

## Integration Details
- Utilizes Odoo JSON-RPC API for communication
- Supports both local and hosted Odoo instances
- Requires proper authentication credentials
- Follows accounting best practices and standards

## MCP Server
- Name: `odoo`
- Functions: `create_customer`, `create_invoice`, `get_financial_summary`, `generate_ceo_briefing`, `create_expense`, `list_customers`, `get_unpaid_invoices`

## Security Considerations
- Credentials stored securely in environment variables
- Financial actions can be configured to require approval
- Audit trail maintained for all financial operations
- Data encryption for sensitive financial information

## Error Handling
- Transaction rollback on errors
- Detailed financial logging for reconciliation
- Graceful degradation when Odoo unavailable
- Notification system for failed operations