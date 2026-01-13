"""Unit tests for Sigma embed URL generation."""

import re
import time
import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime, timedelta

from sigma_embed import get_url
from sigma_embed.utils import decode_jwt_token, extract_jwt_from_url


class TestGetUrlBasics:
    """Test basic functionality of get_url function."""

    @pytest.fixture
    def base_config(self):
        """Base configuration for URL generation."""
        return {
            "client": "test_client_id",
            "user_email": "user@example.com",
            "user_team": "Engineering",
            "path": "https://example.sigmacomputing.com/embed",
            "key": "test_secret_key",
            "account_type": "viewer",
        }

    def test_returns_string(self, base_config):
        """Test that get_url returns a string."""
        result = get_url(**base_config)
        assert isinstance(result, str)

    def test_url_format_is_correct(self, base_config):
        """Test that URL follows expected format with JWT and embed parameters."""
        url = get_url(**base_config)
        assert url.startswith(base_config["path"])
        assert ":jwt=" in url
        assert "&:embed=true" in url

    def test_url_contains_single_jwt_token(self, base_config):
        """Test that URL contains exactly one JWT token."""
        url = get_url(**base_config)
        jwt_count = url.count(":jwt=")
        assert jwt_count == 1

    def test_url_query_parameters_properly_formatted(self, base_config):
        """Test that URL query parameters are properly formatted."""
        url = get_url(**base_config)
        # Should match pattern: path?:jwt=TOKEN&:embed=true
        pattern = r"^https://.*\?:jwt=[^&]+&:embed=true$"
        assert re.match(pattern, url) is not None


class TestJWTPayload:
    """Test JWT payload structure and content."""

    @pytest.fixture
    def base_config(self):
        """Base configuration for URL generation."""
        return {
            "client": "test_client_id",
            "user_email": "user@example.com",
            "user_team": "Engineering",
            "path": "https://example.sigmacomputing.com/embed",
            "key": "test_secret_key",
            "account_type": "viewer",
        }

    def test_payload_contains_all_required_claims(self, base_config):
        """Test that JWT payload contains all required claims."""
        url = get_url(**base_config)
        token = extract_jwt_from_url(url)
        payload = decode_jwt_token(token)

        required_claims = ["iss", "jti", "iat", "exp", "sub", "teams", "account_type"]
        for claim in required_claims:
            assert claim in payload, f"Missing required claim: {claim}"

    def test_issuer_matches_client_id(self, base_config):
        """Test that issuer (iss) matches the provided client ID."""
        url = get_url(**base_config)
        token = extract_jwt_from_url(url)
        payload = decode_jwt_token(token)

        assert payload["iss"] == base_config["client"]

    def test_subject_matches_user_email(self, base_config):
        """Test that subject (sub) matches the user email."""
        url = get_url(**base_config)
        token = extract_jwt_from_url(url)
        payload = decode_jwt_token(token)

        assert payload["sub"] == base_config["user_email"]

    def test_teams_is_list_with_single_team(self, base_config):
        """Test that teams is a list containing the user's team."""
        url = get_url(**base_config)
        token = extract_jwt_from_url(url)
        payload = decode_jwt_token(token)

        assert isinstance(payload["teams"], list)
        assert payload["teams"] == [base_config["user_team"]]

    def test_account_type_is_set(self, base_config):
        """Test that account_type is correctly set in the payload."""
        url = get_url(**base_config)
        token = extract_jwt_from_url(url)
        payload = decode_jwt_token(token)

        assert payload["account_type"] == base_config["account_type"]

    def test_jti_is_unique_string(self, base_config):
        """Test that JWT ID (jti) is a unique string."""
        url1 = get_url(**base_config)
        token1 = extract_jwt_from_url(url1)
        payload1 = decode_jwt_token(token1)

        url2 = get_url(**base_config)
        token2 = extract_jwt_from_url(url2)
        payload2 = decode_jwt_token(token2)

        assert isinstance(payload1["jti"], str)
        assert len(payload1["jti"]) > 0
        # Each call should generate a unique jti
        assert payload1["jti"] != payload2["jti"]

    def test_iat_is_current_timestamp(self, base_config):
        """Test that issued-at (iat) is approximately current time."""
        before = int(time.time())
        url = get_url(**base_config)
        after = int(time.time())

        token = extract_jwt_from_url(url)
        payload = decode_jwt_token(token)

        assert isinstance(payload["iat"], int)
        assert before <= payload["iat"] <= after + 1

    def test_expiration_is_one_hour_later(self, base_config):
        """Test that expiration (exp) is approximately 1 hour after iat."""
        url = get_url(**base_config)
        token = extract_jwt_from_url(url)
        payload = decode_jwt_token(token)

        iat = payload["iat"]
        exp = payload["exp"]
        time_diff = exp - iat

        # Allow 5 second variance
        assert 3595 <= time_diff <= 3605, f"Expected ~3600s, got {time_diff}s"


class TestUserAttributes:
    """Test user_attr parameter handling."""

    @pytest.fixture
    def base_config(self):
        """Base configuration for URL generation."""
        return {
            "client": "test_client_id",
            "user_email": "user@example.com",
            "user_team": "Engineering",
            "path": "https://example.sigmacomputing.com/embed",
            "key": "test_secret_key",
            "account_type": "viewer",
        }

    def test_user_attributes_included_when_provided(self, base_config):
        """Test that user_attributes are included in payload when provided."""
        user_attr = {
            "department": "Engineering",
            "region": "US-West",
        }
        base_config["user_attr"] = user_attr

        url = get_url(**base_config)
        token = extract_jwt_from_url(url)
        payload = decode_jwt_token(token)

        assert "user_attributes" in payload
        assert payload["user_attributes"]["department"] == "Engineering"
        assert payload["user_attributes"]["region"] == "US-West"

    def test_user_attributes_not_included_when_empty_dict(self, base_config):
        """Test that user_attributes are not included when user_attr is empty."""
        base_config["user_attr"] = {}

        url = get_url(**base_config)
        token = extract_jwt_from_url(url)
        payload = decode_jwt_token(token)

        assert "user_attributes" not in payload

    def test_user_attributes_not_included_when_none(self, base_config):
        """Test that user_attributes are not included when user_attr is None."""
        base_config["user_attr"] = None

        url = get_url(**base_config)
        token = extract_jwt_from_url(url)
        payload = decode_jwt_token(token)

        assert "user_attributes" not in payload

    def test_user_attributes_values_converted_to_strings(self, base_config):
        """Test that user_attr values are converted to strings."""
        user_attr = {
            "id": 12345,
            "active": True,
            "score": 98.5,
        }
        base_config["user_attr"] = user_attr

        url = get_url(**base_config)
        token = extract_jwt_from_url(url)
        payload = decode_jwt_token(token)

        user_attributes = payload["user_attributes"]
        assert user_attributes["id"] == "12345"
        assert user_attributes["active"] == "True"
        assert user_attributes["score"] == "98.5"

    def test_user_attributes_with_multiple_custom_attributes(self, base_config):
        """Test user_attr with multiple custom attributes."""
        user_attr = {
            "attribute_1": "value_1",
            "attribute_2": "value_2",
            "attribute_3": "value_3",
        }
        base_config["user_attr"] = user_attr

        url = get_url(**base_config)
        token = extract_jwt_from_url(url)
        payload = decode_jwt_token(token)

        assert len(payload["user_attributes"]) == 3
        for key, value in user_attr.items():
            assert payload["user_attributes"][key] == value


class TestAccountTypes:
    """Test account_type parameter handling."""

    @pytest.fixture
    def base_config(self):
        """Base configuration for URL generation."""
        return {
            "client": "test_client_id",
            "user_email": "user@example.com",
            "user_team": "Engineering",
            "path": "https://example.sigmacomputing.com/embed",
            "key": "test_secret_key",
            "account_type": "viewer",
        }

    def test_account_type_viewer(self, base_config):
        """Test account type viewer."""
        base_config["account_type"] = "viewer"
        url = get_url(**base_config)
        token = extract_jwt_from_url(url)
        payload = decode_jwt_token(token)

        assert payload["account_type"] == "viewer"

    def test_account_type_editor(self, base_config):
        """Test account type editor."""
        base_config["account_type"] = "editor"
        url = get_url(**base_config)
        token = extract_jwt_from_url(url)
        payload = decode_jwt_token(token)

        assert payload["account_type"] == "editor"

    def test_account_type_admin(self, base_config):
        """Test account type admin."""
        base_config["account_type"] = "admin"
        url = get_url(**base_config)
        token = extract_jwt_from_url(url)
        payload = decode_jwt_token(token)

        assert payload["account_type"] == "admin"

    def test_account_type_custom_value(self, base_config):
        """Test that custom account type values are preserved."""
        base_config["account_type"] = "custom_role"
        url = get_url(**base_config)
        token = extract_jwt_from_url(url)
        payload = decode_jwt_token(token)

        assert payload["account_type"] == "custom_role"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
