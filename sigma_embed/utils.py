"""Utility functions for Sigma embed URL generation."""

import jwt
from typing import Dict, Any


def decode_jwt_token(token: str, key: str = None) -> Dict[str, Any]:
    """Decode a JWT token for inspection (without verification).

    This is useful for debugging and understanding the token payload.
    In production, always verify tokens with the proper secret key.

    Args:
        token: The JWT token string to decode
        key: The secret key for verification (optional)

    Returns:
        Dictionary containing the decoded token payload

    Raises:
        jwt.DecodeError: If the token is invalid
    """
    if key:
        return jwt.decode(token, key=key, algorithms=["HS256"])
    else:
        # Decode without verification (for inspection only)
        return jwt.decode(token, options={"verify_signature": False})


def extract_jwt_from_url(url: str) -> str:
    """Extract the JWT token from a Sigma embed URL.

    Args:
        url: The Sigma embed URL

    Returns:
        The JWT token string

    Raises:
        ValueError: If the URL doesn't contain a JWT token
    """
    if ":jwt=" not in url:
        raise ValueError("URL does not contain a JWT token")

    # Extract JWT between :jwt= and &:embed
    start = url.index(":jwt=") + 5
    end = url.index("&:embed", start) if "&:embed" in url[start:] else len(url)
    return url[start:end]


def inspect_url(url: str, key: str = None) -> Dict[str, Any]:
    """Inspect a Sigma embed URL and decode its JWT payload.

    Args:
        url: The Sigma embed URL
        key: The secret key for verification (optional)

    Returns:
        Dictionary containing URL info and decoded JWT payload
    """
    try:
        token = extract_jwt_from_url(url)
        payload = decode_jwt_token(token, key)
        return {
            "valid": True,
            "token": token,
            "payload": payload,
        }
    except Exception as e:
        return {
            "valid": False,
            "error": str(e),
        }
