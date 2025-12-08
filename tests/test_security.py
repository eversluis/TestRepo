"""Tests for security utilities"""
import pytest
from datetime import timedelta
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
)


class TestPasswordHashing:
    """Tests for password hashing functions"""

    def test_password_hash_and_verify(self):
        """Test password hashing and verification"""
        password = "testpassword123"
        hashed = get_password_hash(password)

        # Hash should be different from password
        assert hashed != password
        # Hash should start with bcrypt prefix
        assert hashed.startswith("$2b$")
        # Verification should succeed
        assert verify_password(password, hashed) is True

    def test_verify_wrong_password(self):
        """Test verification fails with wrong password"""
        password = "correctpassword"
        wrong_password = "wrongpassword"
        hashed = get_password_hash(password)

        assert verify_password(wrong_password, hashed) is False

    def test_different_passwords_different_hashes(self):
        """Test different passwords produce different hashes"""
        password1 = "password123"
        password2 = "password456"

        hash1 = get_password_hash(password1)
        hash2 = get_password_hash(password2)

        assert hash1 != hash2

    def test_same_password_different_hashes(self):
        """Test same password produces different hash each time (salt)"""
        password = "testpassword"

        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)

        # Hashes should be different due to random salt
        assert hash1 != hash2
        # But both should verify correctly
        assert verify_password(password, hash1) is True
        assert verify_password(password, hash2) is True


class TestJWTTokens:
    """Tests for JWT token functions"""

    def test_create_access_token(self):
        """Test access token creation"""
        data = {"sub": "123", "email": "test@example.com"}
        token = create_access_token(data)

        assert token is not None
        assert isinstance(token, str)
        # Token should have three parts (header.payload.signature)
        assert len(token.split(".")) == 3

    def test_create_refresh_token(self):
        """Test refresh token creation"""
        data = {"sub": "123"}
        token = create_refresh_token(data)

        assert token is not None
        assert isinstance(token, str)
        assert len(token.split(".")) == 3

    def test_decode_access_token(self):
        """Test decoding access token"""
        data = {"sub": "123", "email": "test@example.com"}
        token = create_access_token(data)
        payload = decode_token(token)

        assert payload is not None
        assert payload["sub"] == "123"
        assert payload["email"] == "test@example.com"
        assert payload["type"] == "access"
        assert "exp" in payload

    def test_decode_refresh_token(self):
        """Test decoding refresh token"""
        data = {"sub": "456"}
        token = create_refresh_token(data)
        payload = decode_token(token)

        assert payload is not None
        assert payload["sub"] == "456"
        assert payload["type"] == "refresh"
        assert "exp" in payload

    def test_decode_invalid_token(self):
        """Test decoding invalid token returns None"""
        invalid_token = "invalid.token.here"
        payload = decode_token(invalid_token)

        assert payload is None

    def test_token_type_differentiation(self):
        """Test access and refresh tokens have different types"""
        data = {"sub": "123"}
        access_token = create_access_token(data)
        refresh_token = create_refresh_token(data)

        access_payload = decode_token(access_token)
        refresh_payload = decode_token(refresh_token)

        assert access_payload["type"] == "access"
        assert refresh_payload["type"] == "refresh"

    def test_access_token_custom_expiration(self):
        """Test access token with custom expiration"""
        data = {"sub": "123"}
        expires_delta = timedelta(minutes=60)
        token = create_access_token(data, expires_delta)
        payload = decode_token(token)

        assert payload is not None
        assert "exp" in payload

    def test_token_contains_expiration(self):
        """Test tokens contain expiration claim"""
        data = {"sub": "123"}
        access_token = create_access_token(data)
        refresh_token = create_refresh_token(data)

        access_payload = decode_token(access_token)
        refresh_payload = decode_token(refresh_token)

        assert "exp" in access_payload
        assert "exp" in refresh_payload
        # Refresh token should expire later than access token
        assert refresh_payload["exp"] > access_payload["exp"]

    def test_decode_empty_token(self):
        """Test decoding empty token"""
        payload = decode_token("")
        assert payload is None

    def test_decode_malformed_token(self):
        """Test decoding malformed token"""
        malformed_tokens = [
            "notavalidtoken",
            "still.not.valid.token.here",
            "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.invalid",
        ]

        for token in malformed_tokens:
            payload = decode_token(token)
            assert payload is None
