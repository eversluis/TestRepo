# User Authentication API

A FastAPI-based authentication system with JWT tokens and GitHub OAuth support.

## Features

- ✅ Email/password registration with secure password hashing (bcrypt)
- ✅ Login with JWT access and refresh tokens
- ✅ Token refresh endpoint for obtaining new access tokens
- ✅ GitHub OAuth integration
- ✅ httpOnly cookies for secure token storage
- ✅ Comprehensive error handling
- ✅ 90%+ test coverage

## Tech Stack

- **FastAPI** - Modern web framework for building APIs
- **SQLAlchemy** - Async ORM for database operations
- **PostgreSQL** - Production database (SQLite for testing)
- **python-jose** - JWT token generation and verification
- **passlib** - Password hashing with bcrypt
- **authlib** - GitHub OAuth integration
- **pytest** - Testing framework with async support

## Project Structure

```
.
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration and settings
│   ├── database.py          # Database connection and session
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── security.py          # Security utilities (JWT, password hashing)
│   └── routers/
│       ├── __init__.py
│       └── auth.py          # Authentication endpoints
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # Test fixtures and configuration
│   └── test_auth.py         # Authentication tests
├── requirements.txt         # Python dependencies
├── .env.example            # Example environment variables
├── pytest.ini              # Pytest configuration
└── README.md               # This file
```

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd TestRepo
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example environment file and update with your settings:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```env
# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/authdb

# JWT Settings (change SECRET_KEY in production!)
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# GitHub OAuth (get from GitHub Developer Settings)
GITHUB_CLIENT_ID=your-github-client-id
GITHUB_CLIENT_SECRET=your-github-client-secret
GITHUB_REDIRECT_URI=http://localhost:8000/auth/github/callback
```

### 5. Set Up PostgreSQL Database

Install PostgreSQL and create a database:

```sql
CREATE DATABASE authdb;
CREATE USER authuser WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE authdb TO authuser;
```

### 6. Create Database Tables

```python
# Run this Python script to create tables
import asyncio
from app.database import engine, Base
from app.models import User

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

asyncio.run(init_db())
```

### 7. Run the Application

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Health Check

- `GET /` - Root endpoint with health status
- `GET /health` - Health check endpoint

### Authentication

#### Register

```bash
POST /auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePassword123!"
}
```

**Response (201 Created):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "is_active": true,
  "is_verified": false
}
```

#### Login

```bash
POST /auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePassword123!"
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGc...",
  "refresh_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

Tokens are also set as httpOnly cookies.

#### Refresh Token

```bash
POST /auth/refresh
Cookie: refresh_token=<refresh_token>
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGc...",
  "refresh_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

#### GitHub OAuth

1. **Initiate OAuth Flow:**
   ```bash
   GET /auth/github
   ```
   Redirects to GitHub authorization page.

2. **OAuth Callback:**
   ```bash
   GET /auth/github/callback?code=<authorization_code>
   ```
   Handles GitHub callback and issues JWT tokens.

#### Logout

```bash
POST /auth/logout
```

Clears authentication cookies.

## Running Tests

Run all tests with coverage:

```bash
pytest
```

Run tests with verbose output:

```bash
pytest -v
```

Run specific test file:

```bash
pytest tests/test_auth.py
```

Generate HTML coverage report:

```bash
pytest --cov=app --cov-report=html
```

The coverage report will be in `htmlcov/index.html`.

## GitHub OAuth Setup

1. Go to GitHub Settings → Developer settings → OAuth Apps
2. Click "New OAuth App"
3. Fill in:
   - **Application name:** Your app name
   - **Homepage URL:** `http://localhost:8000`
   - **Authorization callback URL:** `http://localhost:8000/auth/github/callback`
4. Click "Register application"
5. Copy the Client ID and Client Secret to your `.env` file

## Security Considerations

- **Password Hashing:** Uses bcrypt for secure password storage
- **JWT Tokens:** Short-lived access tokens (30 min) and long-lived refresh tokens (7 days)
- **httpOnly Cookies:** Prevents XSS attacks by making tokens inaccessible to JavaScript
- **Environment Variables:** Sensitive data stored in `.env` (never commit to git)
- **HTTPS:** Use HTTPS in production for secure cookie transmission
- **CORS:** Configure `allow_origins` appropriately for your frontend

## Production Deployment

For production deployment:

1. **Use a strong SECRET_KEY:**
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

2. **Set secure cookie settings:**
   - Ensure `secure=True` in production (requires HTTPS)
   - Configure appropriate CORS origins

3. **Use environment-specific settings:**
   - Separate `.env` files for dev/staging/prod
   - Use proper secret management (AWS Secrets Manager, HashiCorp Vault, etc.)

4. **Database migrations:**
   - Consider using Alembic for database migrations
   - Ensure proper backup strategy

5. **Monitoring and logging:**
   - Add application monitoring
   - Configure structured logging

## API Documentation

FastAPI provides interactive API documentation:

- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

## Testing Coverage

Current test coverage: **≥90%**

Tests cover:
- User registration (success, duplicate email, validation)
- User login (success, invalid credentials)
- Token refresh (success, invalid/missing token)
- GitHub OAuth (mocked flow)
- Password hashing and verification
- JWT token creation and verification
- Health check endpoints
- Error handling and validation

## License

This project is part of the ArchStudio Roadmap.

---

Generated with [Claude Code](https://claude.ai/code)
