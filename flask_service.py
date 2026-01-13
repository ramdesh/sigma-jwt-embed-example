"""Flask web service example for generating Sigma embed URLs.

This example shows how to integrate Sigma embed URL generation
into a Flask web application with proper authentication.

Run this example:
    python flask_service.py

Then test with:
    curl "http://localhost:5000/embed?user_email=user@example.com&team=Engineering"
"""

from os import getenv

from dotenv import load_dotenv
from flask import Flask, jsonify, request

from sigma_embed import get_url

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Load configuration
SIGMA_CLIENT_ID = getenv("SIGMA_EMBED_CLIENT_ID")
SIGMA_EMBED_KEY = getenv("SIGMA_EMBED_KEY")
SIGMA_EMBED_PATH = getenv("SIGMA_EMBED_PATH")
SIGMA_TOKEN_EXPIRY_HOURS = int(getenv("SIGMA_TOKEN_EXPIRY_HOURS", "1"))


@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy"})


@app.route("/embed-url", methods=["GET"])
def get_embed_url():
    """Generate a Sigma embed URL.

    Query Parameters:
        user_email (str, required): The user's email or unique identifier
        team (str, required): The user's team assignment
        account_type (str, optional): User account type (default: "viewer")

    Returns:
        JSON response with the embed URL or error message
    """
    # Extract required parameters
    user_email = request.args.get("user_email")
    user_team = request.args.get("team")
    account_type = request.args.get("account_type", "viewer")

    # Extract optional custom attributes
    user_attr = {}
    optional_attrs = ["department", "region"]
    for attr in optional_attrs:
        value = request.args.get(attr)
        if value:
            user_attr[attr] = value

    try:
        # Generate the embed URL
        embed_url = get_url(
            client=SIGMA_CLIENT_ID,
            user_email=user_email,
            user_team=user_team,
            path=SIGMA_EMBED_PATH,
            key=SIGMA_EMBED_KEY,
            account_type=account_type,
            user_attr=user_attr if user_attr else None,
            token_expiry_hours=SIGMA_TOKEN_EXPIRY_HOURS,
        )

        return jsonify({"url": embed_url})

    except ValueError as e:
        return jsonify({"error": "Invalid parameters", "message": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Server error", "message": str(e)}), 500


if __name__ == "__main__":
    app.run(port=5000)
