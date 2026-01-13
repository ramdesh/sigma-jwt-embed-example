"""Core JWT-based Sigma Computing embed URL generation."""

from datetime import datetime
from datetime import timedelta
from typing import Dict
from typing import Optional
from uuid import uuid4

import jwt

def get_url(
    client: str,
    user_email: str,
    user_team: str,
    path: str,
    key: str,
    account_type: str,
    user_attr: Optional[Dict[str, str]] = None,
    token_expiry_hours: int = 1,
) -> str:
    """Generate embed URL using JWT authentication.

    Args:
        client: Sigma embed client ID
        user_email: Email
        user_team: User's team assignment
        path: Sigma embed endpoint URL
        key: Sigma embed secret key
        account_type: User account type
        user_attr: Optional custom user attributes
        token_expiry_hours: Token expiration time in hours

    Returns:
        The signed JWT embed URL
    """
    # Build the JWT payload following Sigma's specification
    now = datetime.now()
    payload = {
        "iss": client,  # Issuer (client_id)
        "jti": str(uuid4()),  # JWT ID (unique token identifier)
        "iat": int(now.timestamp()),  # Issued at (Unix timestamp)
        "exp": int((now + timedelta(hours=token_expiry_hours)).timestamp()),  # Expiration time
        "sub": user_email,  # Subject (user email)
        "teams": [user_team],  # User teams
        "account_type": account_type,  # Account type
    }

    # Add user attributes if provided and non-empty
    if user_attr:
        user_attr_dict = {key: str(value) for key, value in user_attr.items()}
        payload["user_attributes"] = user_attr_dict

    # Generate JWT token using HS256
    token = jwt.encode(payload, key=key, headers={"kid": client}, algorithm="HS256")

    # Construct the URL with JWT as a query parameter
    frame_url = f"{path}?:jwt={token}&:embed=true"
    return frame_url
