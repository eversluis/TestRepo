import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch, MagicMock

from app.models import User
from app.security import hash_password, verify_password, create_access_token, create_refresh_token, verify_token


class TestRegistration:
    """Tests for user registration endpoint."""

    @pytest.mark.asyncio
    async def test_register_success(self, client: AsyncClient, test_user_data):
        """Test successful user registration."""
        response = await client.post("/auth/register", json=test_user_data)
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == test_user_data["email"]
        assert data["is_active"] is True
        assert data["is_verified"] is False
        assert "id" in data

    @pytest.mark.asyncio
    async def test_register_duplicate_email(self, client: AsyncClient, test_user_data):
        """Test registration with duplicate email fails."""
        # Register first user
        await client.post("/auth/register", json=test_user_data)

        # Try to register again with same email
        response = await client.post("/auth/register", json=test_user_data)
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_register_invalid_email(self, client: AsyncClient):
        """Test registration with invalid email format."""
        response = await client.post("/auth/register", json={
            "email": "invalid-email",
            "password": "TestPassword123!"
        })
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_register_short_password(self, client: AsyncClient):
        """Test registration with password shorter than 8 characters."""
        response = await client.post("/auth/register", json={
            "email": "test@example.com",
            "password": "short"
        })
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_register_missing_fields(self, client: AsyncClient):
        """Test registration with missing required fields."""
        response = await client.post("/auth/register", json={"email": "test@example.com"})
        assert response.status_code == 422

        response = await client.post("/auth/register", json={"password": "TestPassword123!"})
        assert response.status_code == 422


class TestLogin:
    """Tests for user login endpoint."""

    @pytest.mark.asyncio
    async def test_login_success(self, client: AsyncClient, test_user_data):
        """Test successful login."""
        # Register user first
        await client.post("/auth/register", json=test_user_data)

        # Login
        response = await client.post("/auth/login", json=test_user_data)
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

        # Check cookies are set
        assert "access_token" in response.cookies
        assert "refresh_token" in response.cookies

    @pytest.mark.asyncio
    async def test_login_invalid_email(self, client: AsyncClient):
        """Test login with non-existent email."""
        response = await client.post("/auth/login", json={
            "email": "nonexistent@example.com",
            "password": "TestPassword123!"
        })
        assert response.status_code == 401
        assert "invalid" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_login_invalid_password(self, client: AsyncClient, test_user_data):
        """Test login with incorrect password."""
        # Register user first
        await client.post("/auth/register", json=test_user_data)

        # Login with wrong password
        response = await client.post("/auth/login", json={
            "email": test_user_data["email"],
            "password": "WrongPassword123!"
        })
        assert response.status_code == 401
        assert "invalid" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_login_missing_fields(self, client: AsyncClient):
        """Test login with missing required fields."""
        response = await client.post("/auth/login", json={"email": "test@example.com"})
        assert response.status_code == 422

        response = await client.post("/auth/login", json={"password": "TestPassword123!"})
        assert response.status_code == 422


class TestTokenRefresh:
    """Tests for token refresh endpoint."""

    @pytest.mark.asyncio
    async def test_refresh_token_success(self, client: AsyncClient, test_user_data):
        """Test successful token refresh."""
        # Register and login
        await client.post("/auth/register", json=test_user_data)
        login_response = await client.post("/auth/login", json=test_user_data)

        # Get refresh token from cookies
        refresh_token = login_response.cookies.get("refresh_token")

        # Refresh token
        response = await client.post(
            "/auth/refresh",
            cookies={"refresh_token": refresh_token}
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data

    @pytest.mark.asyncio
    async def test_refresh_token_missing(self, client: AsyncClient):
        """Test refresh without token."""
        response = await client.post("/auth/refresh")
        assert response.status_code == 401
        assert "not found" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_refresh_token_invalid(self, client: AsyncClient):
        """Test refresh with invalid token."""
        response = await client.post(
            "/auth/refresh",
            cookies={"refresh_token": "invalid_token"}
        )
        assert response.status_code == 401
        assert "invalid" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_refresh_token_wrong_type(self, client: AsyncClient, test_user_data):
        """Test refresh with access token instead of refresh token."""
        # Register and login
        await client.post("/auth/register", json=test_user_data)
        login_response = await client.post("/auth/login", json=test_user_data)

        # Try to use access token for refresh
        access_token = login_response.cookies.get("access_token")
        response = await client.post(
            "/auth/refresh",
            cookies={"refresh_token": access_token}
        )
        assert response.status_code == 401


class TestGitHubOAuth:
    """Tests for GitHub OAuth endpoints."""

    @pytest.mark.asyncio
    async def test_github_login_redirect(self, client: AsyncClient):
        """Test GitHub OAuth initiation redirects properly."""
        response = await client.get("/auth/github", follow_redirects=False)
        assert response.status_code in [302, 307]  # Redirect status codes

    @pytest.mark.asyncio
    async def test_github_callback_success(self, client: AsyncClient):
        """Test successful GitHub OAuth callback."""
        # Mock OAuth token exchange and user info
        mock_token = {
            "access_token": "mock_access_token",
            "token_type": "bearer"
        }

        mock_user_info = {
            "id": 12345,
            "email": "github_user@example.com",
            "login": "githubuser"
        }

        with patch("app.routers.auth.oauth.github.authorize_access_token", new_callable=AsyncMock) as mock_auth:
            with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
                mock_auth.return_value = mock_token

                # Mock GitHub API responses
                user_response = MagicMock()
                user_response.status_code = 200
                user_response.json.return_value = mock_user_info

                mock_get.return_value = user_response

                # Make request
                response = await client.get("/auth/github/callback?code=test_code")
                assert response.status_code == 200
                data = response.json()
                assert "message" in data
                assert "user" in data
                assert data["user"]["email"] == mock_user_info["email"]

    @pytest.mark.asyncio
    async def test_github_callback_no_email(self, client: AsyncClient):
        """Test GitHub OAuth callback without email."""
        mock_token = {
            "access_token": "mock_access_token",
            "token_type": "bearer"
        }

        mock_user_info = {
            "id": 12345,
            "login": "githubuser"
            # No email
        }

        with patch("app.routers.auth.oauth.github.authorize_access_token", new_callable=AsyncMock) as mock_auth:
            with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
                mock_auth.return_value = mock_token

                # Mock GitHub API response without email
                user_response = MagicMock()
                user_response.status_code = 200
                user_response.json.return_value = mock_user_info

                email_response = MagicMock()
                email_response.status_code = 200
                email_response.json.return_value = []  # No emails

                mock_get.side_effect = [user_response, email_response]

                response = await client.get("/auth/github/callback?code=test_code")
                assert response.status_code == 400
                assert "email" in response.json()["detail"].lower()


class TestLogout:
    """Tests for logout endpoint."""

    @pytest.mark.asyncio
    async def test_logout_success(self, client: AsyncClient, test_user_data):
        """Test successful logout."""
        # Register and login
        await client.post("/auth/register", json=test_user_data)
        await client.post("/auth/login", json=test_user_data)

        # Logout
        response = await client.post("/auth/logout")
        assert response.status_code == 200
        assert "logged out" in response.json()["message"].lower()


class TestSecurity:
    """Tests for security utilities."""

    def test_password_hashing(self):
        """Test password hashing and verification."""
        password = "TestPassword123!"
        hashed = hash_password(password)

        assert hashed != password
        assert verify_password(password, hashed) is True
        assert verify_password("WrongPassword", hashed) is False

    def test_access_token_creation_and_verification(self):
        """Test access token creation and verification."""
        data = {"sub": "test@example.com"}
        token = create_access_token(data)

        assert token is not None
        payload = verify_token(token, token_type="access")
        assert payload is not None
        assert payload["sub"] == "test@example.com"
        assert payload["token_type"] == "access"

    def test_refresh_token_creation_and_verification(self):
        """Test refresh token creation and verification."""
        data = {"sub": "test@example.com"}
        token = create_refresh_token(data)

        assert token is not None
        payload = verify_token(token, token_type="refresh")
        assert payload is not None
        assert payload["sub"] == "test@example.com"
        assert payload["token_type"] == "refresh"

    def test_token_type_mismatch(self):
        """Test that access token fails refresh token verification."""
        data = {"sub": "test@example.com"}
        access_token = create_access_token(data)

        payload = verify_token(access_token, token_type="refresh")
        assert payload is None

    def test_invalid_token_verification(self):
        """Test verification of invalid token."""
        payload = verify_token("invalid_token")
        assert payload is None


class TestHealthEndpoints:
    """Tests for health check endpoints."""

    @pytest.mark.asyncio
    async def test_root_endpoint(self, client: AsyncClient):
        """Test root endpoint."""
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"

    @pytest.mark.asyncio
    async def test_health_endpoint(self, client: AsyncClient):
        """Test health check endpoint."""
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
