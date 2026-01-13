# Sigma Computing JWT Embed Example

A simple, standalone example project demonstrating how to generate secure Sigma Computing embed URLs using JWT signing.

## Overview

Sigma Computing supports embedding reports and dashboards in external applications using JWT-signed URLs. This example demonstrates:

- **JWT Token Generation**: Creating cryptographically signed JWT tokens with Sigma-required claims
- **Secure Embed URL Construction**: Building embed URLs with JWT authentication
- **User Attributes**: Including custom user attributes in the JWT payload

## Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- A valid Sigma Computing embed client ID and secret key

## Quick Start

### 1. Create and Activate Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Your Credentials

Create a `.env` file with your Sigma credentials:

```env
SIGMA_EMBED_CLIENT_ID=your_client_id_here
SIGMA_EMBED_KEY=your_embed_key_here
SIGMA_EMBED_PATH=https://your-instance.sigmacomputing.com/embed
```

#### Flask Web Service Example

```bash
python flask_service.py
```

This runs a simple Flask application that serves embed URLs via HTTP API:

```bash
# Get an embed URL
curl "http://localhost:5000/embed-url?user_email=user@example.com&team=Engineering&account_type=viewer"

# Response:
{
  "url": "https://your-instance.sigmacomputing.com/embed?:jwt=eyJhbGc...&:embed=true"
}
```

### URL Structure

The final embed URL follows this format:

```
{embed_path}?:jwt={jwt_token}&:embed=true
```

Where:
- `embed_path`: Your Sigma instance's embed endpoint (provided by Sigma)
- `jwt_token`: The signed JWT token
- `:embed=true`: Flag indicating this is an embed request

## Usage Example

```python
from sigma_embed import get_url

# Generate an embed URL
embed_url = get_url(
    client="your_client_id",
    user_email="john.doe@example.com",
    user_team="Sales",
    path="https://your-instance.sigmacomputing.com/embed",
    key="your_embed_secret_key",
    account_type="viewer",
    user_attr={"department": "Sales", "region": "US-West"}
)

print(f"Embed URL: {embed_url}")
```


## Environment Variables

- `SIGMA_EMBED_CLIENT_ID`: Your Sigma embed client ID (required)
- `SIGMA_EMBED_KEY`: Your Sigma embed secret key (required)
- `SIGMA_EMBED_PATH`: Your Sigma embed endpoint URL (required)
- `SIGMA_TOKEN_EXPIRY_HOURS`: Token expiration in hours (optional, default: 1)

## Testing

Run the test suite:

```bash
pytest tests/
```

## API Reference

### `get_url(**kwargs)`

Generates a JWT-signed Sigma embed URL.

**Parameters:**
- `client` (str): Sigma embed client ID
- `user_email` (str): Unique external user identifier
- `user_team` (str): User's team assignment
- `path` (str): Sigma embed endpoint URL
- `key` (str): Sigma embed secret key
- `account_type` (str): User account type (default: "viewer")
- `user_attr` (dict, optional): Custom user attributes for filtering

**Returns:**
- `str`: A complete embed URL with signed JWT

**Raises:**
- `ValueError`: If required parameters are missing


## Additional Resources

- [Sigma Computing Embed API Documentation](https://help.sigmacomputing.com/docs/create-an-embed-api-with-json-web-tokens)
- [JWT.io - JWT Introduction](https://jwt.io/introduction)
- [PyJWT Documentation](https://pyjwt.readthedocs.io/)




