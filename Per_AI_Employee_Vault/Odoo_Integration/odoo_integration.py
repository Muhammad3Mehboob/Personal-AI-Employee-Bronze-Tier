"""
Odoo Integration for AI Employee

This module provides integration with Odoo ERP system using JSON-RPC API
to manage accounting, CRM, inventory, and other business processes.
"""

import xmlrpc.client
import json
import logging
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    # Load .env from parent directory (Per_AI_Employee_Vault)
    env_path = Path(__file__).parent.parent / '.env'
    load_dotenv(dotenv_path=env_path)
except ImportError:
    pass  # python-dotenv not installed, continue without it


class OdooIntegration:
    """
    Handles Odoo ERP integration for the AI Employee.
    Provides functionality to interact with Odoo's JSON-RPC API.
    """

    def __init__(self, url: str = None, db: str = None, username: str = None, password: str = None):
        """
        Initialize the Odoo integration.

        Args:
            url: Odoo instance URL (e.g., http://localhost:8069)
            db: Database name
            username: Username for authentication
            password: Password for authentication
        """
        self.url = url or os.getenv('ODOO_URL', 'http://localhost:8069')
        self.db = db or os.getenv('ODOO_DB', 'odoo_db')
        self.username = username or os.getenv('ODOO_USERNAME')
        self.password = password or os.getenv('ODOO_PASSWORD')

        # Set up logging - use direct logger configuration (works even after basicConfig is called)
        log_dir = Path(__file__).parent.parent / 'AI_Employee_Vault' / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.INFO)
        # Clear existing handlers to avoid duplicates
        self.logger.handlers = []
        fh = logging.FileHandler(log_dir / f'odoo_integration_{datetime.now().strftime("%Y%m%d")}.log')
        fh.setLevel(logging.INFO)
        fh.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
        self.logger.addHandler(fh)
        sh = logging.StreamHandler()
        sh.setLevel(logging.INFO)
        sh.setFormatter(logging.Formatter('%(message)s'))
        self.logger.addHandler(sh)

        # Set up the RPC connections
        self.setup_connections()

    def setup_connections(self):
        """
        Set up the XML-RPC connections for authentication and operations.
        """
        try:
            self.common = xmlrpc.client.ServerProxy('{}/xmlrpc/2/common'.format(self.url))
            self.models = xmlrpc.client.ServerProxy('{}/xmlrpc/2/object'.format(self.url))

            # Authenticate and get user ID
            if self.username and self.password:
                self.uid = self.common.authenticate(self.db, self.username, self.password, {})
                if not self.uid:
                    raise Exception("Authentication failed")
                self.logger.info("Successfully connected to Odoo")
            else:
                self.uid = None
                self.logger.warning("Username and password not provided. Connection established but not authenticated.")
        except Exception as e:
            self.logger.error(f"Error setting up Odoo connections: {str(e)}")
            raise

    def authenticate(self, username: str, password: str) -> bool:
        """
        Authenticate with Odoo.

        Args:
            username: Username for authentication
            password: Password for authentication

        Returns:
            True if authentication successful, False otherwise
        """
        try:
            self.uid = self.common.authenticate(self.db, username, password, {})
            if self.uid:
                self.username = username
                self.password = password
                self.logger.info("Successfully authenticated with Odoo")
                return True
            else:
                self.logger.error("Authentication failed")
                return False
        except Exception as e:
            self.logger.error(f"Error authenticating with Odoo: {str(e)}")
            return False

    def search_records(self, model: str, domain: List[List] = None) -> List[int]:
        """
        Search for records in Odoo.

        Args:
            model: Model name (e.g., 'res.partner', 'account.move', 'sale.order')
            domain: Search domain (list of conditions)

        Returns:
            List of record IDs
        """
        if not self.uid:
            raise Exception("Not authenticated with Odoo")

        if domain is None:
            domain = []

        try:
            ids = self.models.execute_kw(
                self.db, self.uid, self.password,
                model, 'search',
                [domain]
            )
            self.logger.info(f"Found {len(ids)} records in {model}")
            return ids
        except Exception as e:
            self.logger.error(f"Error searching records in {model}: {str(e)}")
            raise

    def read_records(self, model: str, ids: List[int], fields: List[str] = None) -> List[Dict]:
        """
        Read records from Odoo.

        Args:
            model: Model name
            ids: List of record IDs to read
            fields: List of fields to read (None means all fields)

        Returns:
            List of dictionaries containing record data
        """
        if not self.uid:
            raise Exception("Not authenticated with Odoo")

        try:
            records = self.models.execute_kw(
                self.db, self.uid, self.password,
                model, 'read',
                [ids],
                {'fields': fields} if fields else {}
            )
            self.logger.info(f"Read {len(records)} records from {model}")
            return records
        except Exception as e:
            self.logger.error(f"Error reading records from {model}: {str(e)}")
            raise

    def create_record(self, model: str, values: Dict) -> int:
        """
        Create a new record in Odoo.

        Args:
            model: Model name
            values: Dictionary of field values

        Returns:
            ID of the created record
        """
        if not self.uid:
            raise Exception("Not authenticated with Odoo")

        try:
            record_id = self.models.execute_kw(
                self.db, self.uid, self.password,
                model, 'create',
                [values]
            )
            self.logger.info(f"Created record in {model} with ID: {record_id}")
            return record_id
        except Exception as e:
            self.logger.error(f"Error creating record in {model}: {str(e)}")
            raise

    def update_record(self, model: str, id: int, values: Dict) -> bool:
        """
        Update an existing record in Odoo.

        Args:
            model: Model name
            id: Record ID
            values: Dictionary of field values to update

        Returns:
            True if update successful
        """
        if not self.uid:
            raise Exception("Not authenticated with Odoo")

        try:
            self.models.execute_kw(
                self.db, self.uid, self.password,
                model, 'write',
                [[id], values]
            )
            self.logger.info(f"Updated record in {model} with ID: {id}")
            return True
        except Exception as e:
            self.logger.error(f"Error updating record in {model} with ID {id}: {str(e)}")
            raise

    def delete_record(self, model: str, id: int) -> bool:
        """
        Delete a record from Odoo.

        Args:
            model: Model name
            id: Record ID

        Returns:
            True if deletion successful
        """
        if not self.uid:
            raise Exception("Not authenticated with Odoo")

        try:
            result = self.models.execute_kw(
                self.db, self.uid, self.password,
                model, 'unlink',
                [[id]]
            )
            self.logger.info(f"Deleted record from {model} with ID: {id}")
            return result
        except Exception as e:
            self.logger.error(f"Error deleting record from {model} with ID {id}: {str(e)}")
            raise

    def search_read(self, model: str, domain: List[List] = None, fields: List[str] = None) -> List[Dict]:
        """
        Combined search and read operation.

        Args:
            model: Model name
            domain: Search domain
            fields: Fields to read

        Returns:
            List of records matching the domain
        """
        if not self.uid:
            raise Exception("Not authenticated with Odoo")

        if domain is None:
            domain = []

        try:
            records = self.models.execute_kw(
                self.db, self.uid, self.password,
                model, 'search_read',
                [domain],
                {'fields': fields} if fields else {}
            )
            self.logger.info(f"Searched and read {len(records)} records from {model}")
            return records
        except Exception as e:
            self.logger.error(f"Error in search_read for {model}: {str(e)}")
            raise

    def get_model_fields(self, model: str) -> Dict:
        """
        Get information about model fields.

        Args:
            model: Model name

        Returns:
            Dictionary containing field information
        """
        if not self.uid:
            raise Exception("Not authenticated with Odoo")

        try:
            fields_info = self.models.execute_kw(
                self.db, self.uid, self.password,
                model, 'fields_get',
                []
            )
            self.logger.info(f"Retrieved field information for {model}")
            return fields_info
        except Exception as e:
            self.logger.error(f"Error getting field information for {model}: {str(e)}")
            raise

    # Specific business methods
    def create_invoice(self, partner_id: int, lines: List[Dict], journal_id: int = None) -> int:
        """
        Create a customer invoice.

        Args:
            partner_id: Customer ID
            lines: List of invoice lines (dict with product_id, quantity, price_unit)
            journal_id: Journal ID (defaults to sales journal)

        Returns:
            Invoice ID
        """
        if not self.uid:
            raise Exception("Not authenticated with Odoo")

        # Prepare invoice values
        invoice_vals = {
            'partner_id': partner_id,
            'move_type': 'out_invoice',  # customer invoice
            'invoice_line_ids': [],
        }

        # Add journal if specified
        if journal_id:
            invoice_vals['journal_id'] = journal_id

        # Add invoice lines
        for line in lines:
            invoice_vals['invoice_line_ids'].append((0, 0, {
                'product_id': line.get('product_id'),
                'quantity': line.get('quantity', 1),
                'price_unit': line.get('price_unit', 0),
                'name': line.get('name', ''),
            }))

        try:
            invoice_id = self.create_record('account.move', invoice_vals)
            self.logger.info(f"Created invoice with ID: {invoice_id}")
            return invoice_id
        except Exception as e:
            self.logger.error(f"Error creating invoice: {str(e)}")
            raise

    def create_customer(self, name: str, email: str = None, phone: str = None, address: str = None) -> int:
        """
        Create a new customer.

        Args:
            name: Customer name
            email: Customer email
            phone: Customer phone
            address: Customer address

        Returns:
            Customer ID
        """
        customer_vals = {
            'name': name,
            'customer_rank': 1,  # Mark as customer
        }

        if email:
            customer_vals['email'] = email
        if phone:
            customer_vals['phone'] = phone
        if address:
            customer_vals['street'] = address

        try:
            customer_id = self.create_record('res.partner', customer_vals)
            self.logger.info(f"Created customer '{name}' with ID: {customer_id}")
            return customer_id
        except Exception as e:
            self.logger.error(f"Error creating customer '{name}': {str(e)}")
            raise

    def get_customers(self) -> List[Dict]:
        """
        Get all customers.

        Returns:
            List of customer records
        """
        domain = [('customer_rank', '>', 0)]  # Only customers
        try:
            customer_ids = self.search_records('res.partner', domain)
            customers = self.read_records('res.partner', customer_ids, ['name', 'email', 'phone', 'street'])
            self.logger.info(f"Retrieved {len(customers)} customers")
            return customers
        except Exception as e:
            self.logger.error(f"Error getting customers: {str(e)}")
            raise

    def get_unpaid_invoices(self) -> List[Dict]:
        """
        Get all unpaid invoices.

        Returns:
            List of unpaid invoice records
        """
        domain = [
            ('move_type', '=', 'out_invoice'),  # Only customer invoices
            ('state', '=', 'posted'),  # Only posted invoices
            ('payment_state', '!=', 'paid')   # Only unpaid invoices
        ]
        try:
            invoice_ids = self.search_records('account.move', domain)
            invoices = self.read_records('account.move', invoice_ids, [
                'name', 'partner_id', 'amount_total', 'amount_residual', 'invoice_date'
            ])
            self.logger.info(f"Retrieved {len(invoices)} unpaid invoices")
            return invoices
        except Exception as e:
            self.logger.error(f"Error getting unpaid invoices: {str(e)}")
            raise

    def create_expense(self, name: str, amount: float, partner_id: int = None, date: str = None) -> int:
        """
        Create an expense.

        Args:
            name: Expense name/description
            amount: Expense amount
            partner_id: Vendor/customer ID
            date: Expense date (YYYY-MM-DD)

        Returns:
            Expense move ID
        """
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')

        expense_vals = {
            'name': name,
            'date': date,
            'move_type': 'entry',  # General journal entry for expenses
            'journal_id': 1,  # Default to miscellaneous journal
            'line_ids': [
                (0, 0, {
                    'name': name,
                    'debit': amount,
                    'credit': 0,
                    'account_id': 1,  # Default expense account - should be configured properly
                }),
                (0, 0, {
                    'name': name,
                    'debit': 0,
                    'credit': amount,
                    'account_id': 1,  # Default payable account - should be configured properly
                })
            ]
        }

        if partner_id:
            expense_vals['partner_id'] = partner_id

        try:
            expense_id = self.create_record('account.move', expense_vals)
            self.logger.info(f"Created expense '{name}' with ID: {expense_id}")
            return expense_id
        except Exception as e:
            self.logger.error(f"Error creating expense '{name}': {str(e)}")
            raise

    def get_financial_summary(self) -> Dict:
        """
        Get a financial summary for reporting.

        Returns:
            Dictionary containing financial summary
        """
        try:
            # Get unpaid invoices (accounts receivable)
            unpaid_invoices = self.get_unpaid_invoices()
            total_receivables = sum(inv.get('amount_residual', 0) for inv in unpaid_invoices)

            # Get recent income (last 30 days)
            from_date = (datetime.now().replace(day=1) - timedelta(days=30)).strftime('%Y-%m-%d')
            income_domain = [
                ('move_type', '=', 'out_invoice'),
                ('state', '=', 'posted'),
                ('invoice_date', '>=', from_date)
            ]
            income_ids = self.search_records('account.move', income_domain)
            income_records = self.read_records('account.move', income_ids, ['amount_total'])
            total_income = sum(rec.get('amount_total', 0) for rec in income_records)

            # Get recent expenses (last 30 days)
            expense_domain = [
                ('move_type', '=', 'entry'),
                ('date', '>=', from_date)
            ]
            expense_ids = self.search_records('account.move', expense_domain)
            expense_records = self.read_records('account.move', expense_ids, ['amount_total'])
            total_expenses = sum(rec.get('amount_total', 0) for rec in expense_records)

            summary = {
                'date_generated': datetime.now().isoformat(),
                'total_receivables': total_receivables,
                'total_income_last_30_days': total_income,
                'total_expenses_last_30_days': total_expenses,
                'net_income_last_30_days': total_income - total_expenses,
                'unpaid_invoices_count': len(unpaid_invoices),
                'recent_income_count': len(income_records),
                'recent_expense_count': len(expense_records)
            }

            self.logger.info("Generated financial summary")
            return summary
        except Exception as e:
            self.logger.error(f"Error generating financial summary: {str(e)}")
            raise

    def generate_ceo_briefing(self) -> str:
        """
        Generate a CEO briefing with business and accounting information.

        Returns:
            Formatted CEO briefing
        """
        try:
            summary = self.get_financial_summary()
            customers = self.get_customers()

            briefing = f"""
# Monday Morning CEO Briefing - {datetime.now().strftime('%Y-%m-%d')}

## Financial Summary
- Total Outstanding Receivables: ${summary['total_receivables']:,.2f}
- Income (Last 30 Days): ${summary['total_income_last_30_days']:,.2f}
- Expenses (Last 30 Days): ${summary['total_expenses_last_30_days']:,.2f}
- Net Income (Last 30 Days): ${summary['net_income_last_30_days']:,.2f}

## Customer Information
- Total Customers: {len(customers)}
- Unpaid Invoices: {summary['unpaid_invoices_count']}

## Action Items
- Follow up on {summary['unpaid_invoices_count']} outstanding invoices
- Review expenses to optimize costs

## Recommendations
- Prioritize collection efforts on high-value receivables
- Consider offering early payment discounts to improve cash flow

Generated by AI Employee Odoo Integration
            """
            return briefing.strip()
        except Exception as e:
            self.logger.error(f"Error generating CEO briefing: {str(e)}")
            raise


def main():
    """
    Main function for testing the Odoo integration.
    """
    # Initialize the integration with default values
    # In a real implementation, these would come from environment variables or configuration
    odoo = OdooIntegration()

    print("Odoo Integration Module")
    print("=======================")

    # Example usage (these would require a running Odoo instance to work)
    try:
        # Connect to Odoo (this would need real credentials)
        # odoo.authenticate('admin', 'password')

        # Generate a sample CEO briefing
        sample_briefing = odoo.generate_ceo_briefing()
        print(f"Sample CEO Briefing:\n{sample_briefing}")

    except Exception as e:
        print(f"Error in Odoo integration (expected if Odoo is not running): {str(e)}")
        print("Note: This is expected if Odoo is not running at http://localhost:8069")


if __name__ == "__main__":
    main()