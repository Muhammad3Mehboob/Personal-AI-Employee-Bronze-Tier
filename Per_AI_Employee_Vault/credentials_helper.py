"""Credentials helper module for secure SMTP and credential manager access.

This module provides a minimal local implementation for environments where the
full secure credential manager is not yet available.
"""

import os
from typing import Dict, Any, Optional


def get_smtp_credentials() -> Optional[Dict[str, Any]]:
    """Load SMTP credentials from environment variables as a fallback."""
    username = os.getenv('SMTP_USERNAME')
    password = os.getenv('SMTP_PASSWORD')
    if not username or not password:
        return None

    return {
        'server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
        'port': int(os.getenv('SMTP_PORT', '587')),
        'username': username,
        'password': password,
        'use_tls': os.getenv('SMTP_USE_TLS', 'true').lower() == 'true',
    }


def get_credentials_manager() -> Optional[Any]:
    """Return a credentials manager placeholder.

    This is a compatibility helper for code paths that expect a manager object.
    """
    return None
