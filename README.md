# Authentication API

A comprehensive FastAPI-based authentication system with JWT tokens and GitHub OAuth support.

## Features

- ✅ **Email/Password Registration**: Secure user registration with password hashing
- ✅ **JWT Authentication**: Access and refresh tokens stored as httpOnly cookies
- ✅ **Token Refresh**: Endpoint to refresh access tokens using refresh tokens
- ✅ **GitHub OAuth**: OAuth 2.0 integration with GitHub
- ✅ **Secure Password Storage**: Bcrypt password hashing via passlib
- ✅ **PostgreSQL Database**: SQLAlchemy ORM with PostgreSQL backend
- ✅ **Proper Error Handling**: Comprehensive error responses for invalid data

## Project Structure

```
TestRepo/
├── app/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py         # Application configuration
│   │   ├── database.py       # Database connection and session
│   │   └── security.py       # JWT and password hashing utilities
│   ├── models/
│   │   ├── __init__.py
│   │   └── user.py           # User database model
│   ├── routers/
│   │   ├── __init__.py
│   │   └── auth.py           # Authentication endpoints
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── user.py           # Pydantic schemas
│   ├── services/
│   │   ├── __init__.py
│   │   └── auth_service.py   # Authentication business logic
│   ├── __init__.py
│   └── main.py               # FastAPI application
├── .env.example              # Example environment variables
├── requirements.txt          # Python dependencies
├── run.py                    # Application runner
└── README.md                 # This file
```

## Installation

### Prerequisites

- Python 3.9+
- PostgreSQL 12+

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/eversluis/TestRepo.git
   cd TestRepo
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up PostgreSQL database**
   ```bash
   createdb auth_db
   ```

5. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and fill in your values:
   - `DATABASE_URL`: PostgreSQL connection string
   - `SECRET_KEY`: Generate with `openssl rand -hex 32`
   - GitHub OAuth credentials (see below)

6. **Set up GitHub OAuth** (optional)
   - Go to GitHub Settings → Developer settings → OAuth Apps
   - Create a new OAuth App
   - Set Authorization callback URL to `http://localhost:8000/auth/github/callback`
   - Copy Client ID and Client Secret to `.env`

## Running the Application

```bash
python run.py
```

Or with uvicorn directly:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### 1. Register (POST /auth/register)

Register a new user with email and password.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response (201):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "is_active": true,
  "github_id": null,
  "created_at": "2025-12-08T12:00:00Z"
}
```

**Error Responses:**
- `400`: Email already registered
- `422`: Validation error (invalid email, password too short)
- `500`: Server error

### 2. Login (POST /auth/login)

Authenticate with email and password, returns JWT tokens.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

Tokens are also set as httpOnly cookies:
- `access_token` (expires in 30 minutes)
- `refresh_token` (expires in 7 days)

**Error Responses:**
- `401`: Incorrect email or password
- `403`: User account is inactive
- `422`: Validation error

### 3. Refresh Token (POST /auth/refresh)

Get a new access token using a refresh token.

**Request:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

**Error Responses:**
- `401`: Invalid or expired refresh token

### 4. GitHub OAuth Login (GET /auth/github)

Initiate GitHub OAuth flow. Redirects to GitHub authorization page.

**Usage:**
Navigate to: `http://localhost:8000/auth/github`

### 5. GitHub OAuth Callback (GET /auth/github/callback)

GitHub OAuth callback endpoint (handled automatically).

**Response (200):**
```json
{
  "message": "Successfully authenticated with GitHub",
  "tokens": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "bearer"
  }
}
```

**Error Responses:**
- `400`: GitHub OAuth failed or could not retrieve user information

### 6. Logout (POST /auth/logout)

Clear authentication cookies.

**Response (200):**
```json
{
  "message": "Successfully logged out"
}
```

## Security Features

### Password Security
- Minimum 8 characters required
- Passwords hashed using bcrypt (passlib)
- Passwords never stored in plain text

### JWT Tokens
- Access tokens expire in 30 minutes (configurable)
- Refresh tokens expire in 7 days (configurable)
- Tokens include type verification (access vs refresh)
- HS256 algorithm with secret key

### Cookie Security
- httpOnly: Prevents JavaScript access
- secure: HTTPS only (configure for production)
- samesite: CSRF protection

### Database Security
- SQL injection protection via SQLAlchemy ORM
- Unique constraints on email and github_id
- Password field nullable for OAuth-only users

## Configuration

All configuration is done via environment variables (`.env` file):

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | Required |
| `SECRET_KEY` | JWT signing secret | Required |
| `ALGORITHM` | JWT algorithm | HS256 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime | 30 |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token lifetime | 7 |
| `GITHUB_CLIENT_ID` | GitHub OAuth client ID | Required for OAuth |
| `GITHUB_CLIENT_SECRET` | GitHub OAuth client secret | Required for OAuth |
| `GITHUB_REDIRECT_URI` | OAuth callback URL | http://localhost:8000/auth/github/callback |
| `APP_HOST` | Server host | 0.0.0.0 |
| `APP_PORT` | Server port | 8000 |

## Database Schema

### Users Table

| Column | Type | Constraints |
|--------|------|-------------|
| id | Integer | Primary Key |
| email | String | Unique, Not Null, Indexed |
| hashed_password | String | Nullable (for OAuth-only) |
| github_id | String | Unique, Nullable, Indexed |
| is_active | Boolean | Default: True |
| created_at | DateTime | Auto-generated |
| updated_at | DateTime | Auto-updated |

## Development

### Running Tests

(Tests not yet implemented. Consider adding pytest tests.)

### Code Style

The project follows PEP 8 style guidelines.

## Production Deployment

Before deploying to production:

1. **Generate a strong SECRET_KEY**
   ```bash
   openssl rand -hex 32
   ```

2. **Set secure cookie settings**
   - Ensure `secure=True` for cookies (requires HTTPS)
   - Configure CORS appropriately

3. **Use environment-specific DATABASE_URL**
   - Use managed PostgreSQL service
   - Enable SSL connections

4. **Set up proper CORS origins**
   - Replace `allow_origins=["*"]` with specific domains

5. **Enable HTTPS**
   - Use reverse proxy (nginx, Caddy)
   - Or deploy on platform with HTTPS (Heroku, Railway, etc.)

6. **Configure GitHub OAuth**
   - Update redirect URI to production URL
   - Use production GitHub OAuth app

## License

MIT

## Related Issues

Implements: #155 - User Authentication (JWT + GitHub OAuth)
