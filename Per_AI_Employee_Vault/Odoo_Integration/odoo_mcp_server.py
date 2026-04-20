"""
Odoo MCP Server for AI Employee

This MCP server provides Claude Code with access to Odoo ERP capabilities
through the Model Context Protocol.
"""

import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List
import sys
import os

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    # Load .env from parent directory (Per_AI_Employee_Vault)
    env_path = Path(__file__).parent.parent / '.env'
    load_dotenv(dotenv_path=env_path)
except ImportError:
    pass  # python-dotenv not installed, continue without it

# Add the parent directory to the path so we can import the odoo integration
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from Odoo_Integration.odoo_integration import OdooIntegration


async def handle_list_customers(odoo_client: OdooIntegration) -> Dict[str, Any]:
    """
    Handle the list_customers capability.

    Returns:
        Dictionary containing list of customers
    """
    try:
        customers = odoo_client.get_customers()
        return {
            "customers": customers,
            "status": "success",
            "message": f"Retrieved {len(customers)} customers"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


async def handle_create_customer(odoo_client: OdooIntegration, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle the create_customer capability.

    Args:
        params: Dictionary containing customer information

    Returns:
        Dictionary containing result of customer creation
    """
    try:
        name = params.get("name")
        email = params.get("email")
        phone = params.get("phone")
        address = params.get("address")

        if not name:
            return {
                "error": "Customer name is required",
                "status": "error"
            }

        customer_id = odoo_client.create_customer(name, email, phone, address)
        return {
            "customer_id": customer_id,
            "status": "success",
            "message": f"Created customer '{name}' with ID {customer_id}"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


async def handle_create_invoice(odoo_client: OdooIntegration, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle the create_invoice capability.

    Args:
        params: Dictionary containing invoice information

    Returns:
        Dictionary containing result of invoice creation
    """
    try:
        partner_id = params.get("partner_id")
        lines = params.get("lines", [])

        if not partner_id:
            return {
                "error": "Partner ID is required",
                "status": "error"
            }

        if not lines:
            return {
                "error": "At least one invoice line is required",
                "status": "error"
            }

        invoice_id = odoo_client.create_invoice(partner_id, lines)
        return {
            "invoice_id": invoice_id,
            "status": "success",
            "message": f"Created invoice with ID {invoice_id}"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


async def handle_get_unpaid_invoices(odoo_client: OdooIntegration) -> Dict[str, Any]:
    """
    Handle the get_unpaid_invoices capability.

    Returns:
        Dictionary containing list of unpaid invoices
    """
    try:
        invoices = odoo_client.get_unpaid_invoices()
        return {
            "invoices": invoices,
            "status": "success",
            "message": f"Retrieved {len(invoices)} unpaid invoices"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


async def handle_generate_ceo_briefing(odoo_client: OdooIntegration) -> Dict[str, Any]:
    """
    Handle the generate_ceo_briefing capability.

    Returns:
        Dictionary containing CEO briefing
    """
    try:
        briefing = odoo_client.generate_ceo_briefing()
        return {
            "briefing": briefing,
            "status": "success",
            "message": "Generated CEO briefing successfully"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


async def handle_get_financial_summary(odoo_client: OdooIntegration) -> Dict[str, Any]:
    """
    Handle the get_financial_summary capability.

    Returns:
        Dictionary containing financial summary
    """
    try:
        summary = odoo_client.get_financial_summary()
        return {
            "summary": summary,
            "status": "success",
            "message": "Retrieved financial summary"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


async def handle_create_expense(odoo_client: OdooIntegration, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle the create_expense capability.

    Args:
        params: Dictionary containing expense information

    Returns:
        Dictionary containing result of expense creation
    """
    try:
        name = params.get("name")
        amount = params.get("amount")
        partner_id = params.get("partner_id")
        date = params.get("date")

        if not name or amount is None:
            return {
                "error": "Expense name and amount are required",
                "status": "error"
            }

        expense_id = odoo_client.create_expense(name, amount, partner_id, date)
        return {
            "expense_id": expense_id,
            "status": "success",
            "message": f"Created expense '{name}' with ID {expense_id}"
        }
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


def create_odoo_client(config: Dict[str, str]) -> OdooIntegration:
    """
    Create an OdooIntegration client with the given configuration.

    Args:
        config: Dictionary containing connection parameters

    Returns:
        OdooIntegration instance
    """
    url = config.get("url", "http://localhost:8069")
    db = config.get("db", "odoo_db")
    username = config.get("username")
    password = config.get("password")

    return OdooIntegration(url=url, db=db, username=username, password=password)


async def main():
    """
    Main function for the Odoo MCP server.
    This would typically interface with the MCP protocol,
    but for demonstration purposes we'll simulate the interaction.
    """
    # Set up logging
    log_dir = Path('./Logs')
    log_dir.mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_dir / f'odoo_mcp_server_{datetime.now().strftime("%Y%m%d")}.log'),
            logging.StreamHandler()
        ]
    )
    logger = logging.getLogger(__name__)

    print("Odoo MCP Server for AI Employee")
    print("===============================")
    print("Capabilities:")
    print("- list_customers: Retrieve all customers")
    print("- create_customer: Create a new customer")
    print("- create_invoice: Create a new invoice")
    print("- get_unpaid_invoices: Retrieve all unpaid invoices")
    print("- generate_ceo_briefing: Generate CEO briefing with financial data")
    print("- get_financial_summary: Get financial summary")
    print("- create_expense: Create an expense entry")
    print()

    # Example configuration
    config = {
        "url": os.getenv("ODOO_URL", "http://localhost:8069"),
        "db": os.getenv("ODOO_DB", "odoo_db"),
        "username": os.getenv("ODOO_USERNAME"),
        "password": os.getenv("ODOO_PASSWORD")
    }

    # Create the Odoo client
    odoo_client = create_odoo_client(config)

    # If we had proper MCP implementation, we would listen for requests here
    # For now, we'll simulate a few operations
    print("Simulating operations (requires Odoo to be running):")

    try:
        # Try to authenticate (this will fail if Odoo is not running)
        if config["username"] and config["password"]:
            success = odoo_client.authenticate(config["username"], config["password"])
            if success:
                print("[SUCCESS] Successfully authenticated with Odoo")

                # Simulate getting financial summary
                summary_result = await handle_get_financial_summary(odoo_client)
                if summary_result["status"] == "success":
                    print(f"[SUCCESS] Retrieved financial summary")
                else:
                    print(f"[FAILED] Failed to get financial summary: {summary_result['error']}")

                # Simulate getting customers
                customers_result = await handle_list_customers(odoo_client)
                if customers_result["status"] == "success":
                    print(f"[SUCCESS] Retrieved {len(customers_result['customers'])} customers")
                else:
                    print(f"[FAILED] Failed to get customers: {customers_result['error']}")
            else:
                print("[FAILED] Failed to authenticate with Odoo")
        else:
            print("! Skipping authentication - no credentials provided")
            print("! Provide ODOO_USERNAME and ODOO_PASSWORD environment variables to test fully")

    except Exception as e:
        print(f"! Error connecting to Odoo: {str(e)}")
        print("! Make sure Odoo is running at http://localhost:8069")


if __name__ == "__main__":
    asyncio.run(main())