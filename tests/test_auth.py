"""Tests for authentication endpoints"""
import pytest
from fastapi import status
from unittest.mock import Mock, patch, AsyncMock
from app.models.user import User
from app.core.security import create_access_token, create_refresh_token, get_password_hash


class TestUserRegistration:
    """Tests for user registration endpoint"""

    def test_register_success(self, client, test_user_data):
        """Test successful user registration"""
        response = client.post("/auth/register", json=test_user_data)
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["email"] == test_user_data["email"]
        assert "id" in data
        assert data["is_active"] is True
        assert "password" not in data
        assert "hashed_password" not in data

    def test_register_duplicate_email(self, client, test_user_data):
        """Test registration with duplicate email fails"""
        # Register first user
        client.post("/auth/register", json=test_user_data)
        # Try to register again with same email
        response = client.post("/auth/register", json=test_user_data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "already registered" in response.json()["detail"].lower()

    def test_register_invalid_email(self, client):
        """Test registration with invalid email format"""
        response = client.post(
            "/auth/register", json={"email": "invalid-email", "password": "testpass123"}
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_register_short_password(self, client):
        """Test registration with password too short"""
        response = client.post(
            "/auth/register", json={"email": "test@example.com", "password": "short"}
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_register_missing_fields(self, client):
        """Test registration with missing required fields"""
        response = client.post("/auth/register", json={"email": "test@example.com"})
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

        response = client.post("/auth/register", json={"password": "testpass123"})
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_password_is_hashed(self, client, db, test_user_data):
        """Test that password is hashed in database"""
        client.post("/auth/register", json=test_user_data)
        user = db.query(User).filter(User.email == test_user_data["email"]).first()
        assert user is not None
        assert user.hashed_password != test_user_data["password"]
        assert user.hashed_password.startswith("$2b$")  # bcrypt hash


class TestUserLogin:
    """Tests for user login endpoint"""

    def test_login_success(self, client, test_user_data):
        """Test successful login"""
        # Register user first
        client.post("/auth/register", json=test_user_data)
        # Login
        response = client.post("/auth/login", json=test_user_data)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        # Check cookies are set
        assert "access_token" in response.cookies
        assert "refresh_token" in response.cookies

    def test_login_wrong_password(self, client, test_user_data):
        """Test login with wrong password"""
        # Register user first
        client.post("/auth/register", json=test_user_data)
        # Try to login with wrong password
        response = client.post(
            "/auth/login",
            json={"email": test_user_data["email"], "password": "wrongpassword"},
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "incorrect" in response.json()["detail"].lower()

    def test_login_nonexistent_user(self, client):
        """Test login with non-existent user"""
        response = client.post(
            "/auth/login",
            json={"email": "nonexistent@example.com", "password": "password123"},
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_login_invalid_email_format(self, client):
        """Test login with invalid email format"""
        response = client.post(
            "/auth/login", json={"email": "invalid-email", "password": "password123"}
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_login_inactive_user(self, client, db, test_user_data):
        """Test login with inactive user account"""
        # Register user
        client.post("/auth/register", json=test_user_data)
        # Deactivate user
        user = db.query(User).filter(User.email == test_user_data["email"]).first()
        user.is_active = False
        db.commit()
        # Try to login
        response = client.post("/auth/login", json=test_user_data)
        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert "inactive" in response.json()["detail"].lower()

    def test_login_oauth_user_without_password(self, client, db):
        """Test login fails for OAuth user without password"""
        # Create OAuth user without password
        user = User(email="oauth@example.com", github_id="12345")
        db.add(user)
        db.commit()
        # Try to login
        response = client.post(
            "/auth/login", json={"email": "oauth@example.com", "password": "anypassword"}
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestTokenRefresh:
    """Tests for token refresh endpoint"""

    def test_refresh_token_success(self, client, test_user_data):
        """Test successful token refresh"""
        # Register and login
        client.post("/auth/register", json=test_user_data)
        login_response = client.post("/auth/login", json=test_user_data)
        refresh_token = login_response.json()["refresh_token"]

        # Refresh token
        response = client.post(
            "/auth/refresh", cookies={"refresh_token": refresh_token}
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        # New access token should be different
        assert data["access_token"] != login_response.json()["access_token"]

    def test_refresh_token_missing(self, client):
        """Test refresh without token fails"""
        response = client.post("/auth/refresh")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "not provided" in response.json()["detail"].lower()

    def test_refresh_token_invalid(self, client):
        """Test refresh with invalid token fails"""
        response = client.post("/auth/refresh", cookies={"refresh_token": "invalid-token"})
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_refresh_with_access_token_fails(self, client, test_user_data, db):
        """Test that access token cannot be used for refresh"""
        # Register and login
        client.post("/auth/register", json=test_user_data)
        login_response = client.post("/auth/login", json=test_user_data)
        access_token = login_response.json()["access_token"]

        # Try to use access token for refresh
        response = client.post("/auth/refresh", cookies={"refresh_token": access_token})
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "invalid" in response.json()["detail"].lower()

    def test_refresh_inactive_user(self, client, db, test_user_data):
        """Test refresh fails for inactive user"""
        # Register and login
        client.post("/auth/register", json=test_user_data)
        login_response = client.post("/auth/login", json=test_user_data)
        refresh_token = login_response.json()["refresh_token"]

        # Deactivate user
        user = db.query(User).filter(User.email == test_user_data["email"]).first()
        user.is_active = False
        db.commit()

        # Try to refresh
        response = client.post("/auth/refresh", cookies={"refresh_token": refresh_token})
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestGitHubOAuth:
    """Tests for GitHub OAuth endpoints"""

    def test_github_login_redirect(self, client):
        """Test GitHub OAuth initiates redirect"""
        with patch("app.routes.auth.oauth.github.authorize_redirect") as mock_redirect:
            mock_redirect.return_value = Mock(status_code=302)
            response = client.get("/auth/github", follow_redirects=False)
            # Should attempt to redirect
            mock_redirect.assert_called_once()

    @pytest.mark.asyncio
    async def test_github_callback_success(self, client, db):
        """Test successful GitHub OAuth callback"""
        mock_token = {"access_token": "github_token"}
        mock_user_info = {
            "id": 12345,
            "email": "github@example.com",
            "login": "testuser",
        }

        with patch("app.routes.auth.oauth.github.authorize_access_token", new_callable=AsyncMock) as mock_token_fn, \
             patch("app.routes.auth.oauth.github.get", new_callable=AsyncMock) as mock_get:

            mock_token_fn.return_value = mock_token
            mock_response = AsyncMock()
            mock_response.json.return_value = mock_user_info
            mock_get.return_value = mock_response

            response = client.get("/auth/github/callback?code=test_code")

            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert "access_token" in data
            assert "refresh_token" in data
            assert "user" in data
            assert data["user"]["email"] == "github@example.com"

            # Check user was created in database
            user = db.query(User).filter(User.github_id == "12345").first()
            assert user is not None
            assert user.email == "github@example.com"

    @pytest.mark.asyncio
    async def test_github_callback_existing_user(self, client, db):
        """Test GitHub OAuth with existing user"""
        # Create existing user
        existing_user = User(email="github@example.com", github_id="12345")
        db.add(existing_user)
        db.commit()

        mock_token = {"access_token": "github_token"}
        mock_user_info = {"id": 12345, "email": "github@example.com"}

        with patch("app.routes.auth.oauth.github.authorize_access_token", new_callable=AsyncMock) as mock_token_fn, \
             patch("app.routes.auth.oauth.github.get", new_callable=AsyncMock) as mock_get:

            mock_token_fn.return_value = mock_token
            mock_response = AsyncMock()
            mock_response.json.return_value = mock_user_info
            mock_get.return_value = mock_response

            response = client.get("/auth/github/callback?code=test_code")

            assert response.status_code == status.HTTP_200_OK
            # Should not create duplicate
            users = db.query(User).filter(User.github_id == "12345").all()
            assert len(users) == 1

    @pytest.mark.asyncio
    async def test_github_callback_link_existing_email(self, client, db, test_user_data):
        """Test GitHub OAuth links to existing email account"""
        # Register user with email/password
        client.post("/auth/register", json=test_user_data)

        mock_token = {"access_token": "github_token"}
        mock_user_info = {"id": 12345, "email": test_user_data["email"]}

        with patch("app.routes.auth.oauth.github.authorize_access_token", new_callable=AsyncMock) as mock_token_fn, \
             patch("app.routes.auth.oauth.github.get", new_callable=AsyncMock) as mock_get:

            mock_token_fn.return_value = mock_token
            mock_response = AsyncMock()
            mock_response.json.return_value = mock_user_info
            mock_get.return_value = mock_response

            response = client.get("/auth/github/callback?code=test_code")

            assert response.status_code == status.HTTP_200_OK
            # User should have GitHub ID linked
            user = db.query(User).filter(User.email == test_user_data["email"]).first()
            assert user.github_id == "12345"

    @pytest.mark.asyncio
    async def test_github_callback_no_email(self, client):
        """Test GitHub OAuth fails without email"""
        mock_token = {"access_token": "github_token"}
        mock_user_info = {"id": 12345, "email": None}

        with patch("app.routes.auth.oauth.github.authorize_access_token", new_callable=AsyncMock) as mock_token_fn, \
             patch("app.routes.auth.oauth.github.get", new_callable=AsyncMock) as mock_get:

            mock_token_fn.return_value = mock_token
            # First call returns no email
            mock_response_1 = AsyncMock()
            mock_response_1.json.return_value = mock_user_info
            # Second call also returns no emails
            mock_response_2 = AsyncMock()
            mock_response_2.json.return_value = []
            mock_get.side_effect = [mock_response_1, mock_response_2]

            response = client.get("/auth/github/callback?code=test_code")

            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "email" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_github_callback_token_exchange_fails(self, client):
        """Test GitHub OAuth handles token exchange failure"""
        with patch("app.routes.auth.oauth.github.authorize_access_token", new_callable=AsyncMock) as mock_token_fn:
            mock_token_fn.side_effect = Exception("Token exchange failed")

            response = client.get("/auth/github/callback?code=test_code")

            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "authorization code" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_github_callback_inactive_user(self, client, db):
        """Test GitHub OAuth fails for inactive user"""
        # Create inactive user
        user = User(email="github@example.com", github_id="12345", is_active=False)
        db.add(user)
        db.commit()

        mock_token = {"access_token": "github_token"}
        mock_user_info = {"id": 12345, "email": "github@example.com"}

        with patch("app.routes.auth.oauth.github.authorize_access_token", new_callable=AsyncMock) as mock_token_fn, \
             patch("app.routes.auth.oauth.github.get", new_callable=AsyncMock) as mock_get:

            mock_token_fn.return_value = mock_token
            mock_response = AsyncMock()
            mock_response.json.return_value = mock_user_info
            mock_get.return_value = mock_response

            response = client.get("/auth/github/callback?code=test_code")

            assert response.status_code == status.HTTP_403_FORBIDDEN
            assert "inactive" in response.json()["detail"].lower()


class TestLogout:
    """Tests for logout endpoint"""

    def test_logout_success(self, client, test_user_data):
        """Test successful logout"""
        # Register and login
        client.post("/auth/register", json=test_user_data)
        client.post("/auth/login", json=test_user_data)

        # Logout
        response = client.post("/auth/logout")
        assert response.status_code == status.HTTP_200_OK
        assert "logged out" in response.json()["detail"].lower()

    def test_logout_clears_cookies(self, client, test_user_data):
        """Test that logout clears authentication cookies"""
        # Register and login
        client.post("/auth/register", json=test_user_data)
        login_response = client.post("/auth/login", json=test_user_data)

        # Verify cookies are set
        assert "access_token" in login_response.cookies
        assert "refresh_token" in login_response.cookies

        # Logout
        logout_response = client.post("/auth/logout")

        # Cookies should be cleared (empty values)
        assert logout_response.cookies.get("access_token", "") == ""
        assert logout_response.cookies.get("refresh_token", "") == ""


class TestHealthEndpoints:
    """Tests for health check endpoints"""

    def test_root_endpoint(self, client):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "message" in data
        assert "status" in data

    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "healthy"
