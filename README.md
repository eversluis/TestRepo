# User Authentication API

A FastAPI-based authentication system with JWT tokens and GitHub OAuth integration.

## Features

- **Email/Password Authentication**: Register and login with email and password
- **JWT Tokens**: Access and refresh tokens stored as httpOnly cookies
- **Token Refresh**: Automatic token refresh mechanism
- **GitHub OAuth**: Social login with GitHub
- **Password Security**: Bcrypt password hashing
- **PostgreSQL Database**: Async PostgreSQL with SQLAlchemy
- **CORS Support**: Configurable CORS origins

## Tech Stack

- **FastAPI**: Modern, fast web framework
- **SQLAlchemy**: Async ORM for database operations
- **PostgreSQL**: Production-ready database
- **python-jose**: JWT token generation and validation
- **passlib**: Password hashing with bcrypt
- **authlib**: OAuth 2.0 client library
- **Pydantic**: Data validation and settings management

## Project Structure

```
app/
├── __init__.py
├── main.py              # FastAPI application entry point
├── config.py            # Configuration and settings
├── database.py          # Database connection and session
├── models.py            # SQLAlchemy models
├── schemas.py           # Pydantic schemas
├── auth.py              # Authentication utilities (JWT, password hashing)
├── dependencies.py      # FastAPI dependencies
└── routers/
    ├── __init__.py
    └── auth.py          # Authentication endpoints
```

## Setup

### Prerequisites

- Python 3.9+
- PostgreSQL 14+

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd TestRepo
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file from the example:
```bash
cp .env.example .env
```

5. Configure your `.env` file with your settings:
```env
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/auth_db
SECRET_KEY=your-secret-key-change-in-production
GITHUB_CLIENT_ID=your-github-client-id
GITHUB_CLIENT_SECRET=your-github-client-secret
GITHUB_REDIRECT_URI=http://localhost:8000/auth/github/callback
```

### Database Setup

1. Create a PostgreSQL database:
```sql
CREATE DATABASE auth_db;
```

2. The application will automatically create tables on startup.

### GitHub OAuth Setup

1. Go to GitHub Settings > Developer settings > OAuth Apps
2. Create a new OAuth App
3. Set the Authorization callback URL to: `http://localhost:8000/auth/github/callback`
4. Copy the Client ID and Client Secret to your `.env` file

## Running the Application

Start the development server:
```bash
uvicorn app.main:app --reload
```

The API will be available at:
- API: http://localhost:8000
- Interactive docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

## API Endpoints

### Authentication

#### Register
```http
POST /auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

#### Login
```http
POST /auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

Returns JWT tokens as httpOnly cookies:
- `access_token`: Short-lived token (30 minutes)
- `refresh_token`: Long-lived token (7 days)

#### Refresh Token
```http
POST /auth/refresh
```

Issues a new access token using the refresh token cookie.

#### Logout
```http
POST /auth/logout
```

Clears authentication cookies.

#### Get Current User
```http
GET /auth/me
```

Returns the currently authenticated user's information.

### GitHub OAuth

#### Initiate GitHub Login
```http
GET /auth/github/login
```

Redirects to GitHub authorization page.

#### GitHub Callback
```http
GET /auth/github/callback?code=...&state=...
```

Handles GitHub OAuth callback and issues JWT tokens.

## Security Features

- **Password Hashing**: Passwords are hashed using bcrypt
- **httpOnly Cookies**: Tokens stored in httpOnly cookies to prevent XSS
- **Secure Cookies**: Cookies marked as secure (HTTPS only)
- **SameSite Protection**: Cookies set with SameSite=lax
- **Token Expiration**: Access tokens expire after 30 minutes
- **Refresh Tokens**: Refresh tokens expire after 7 days
- **Email Validation**: Email format validation using Pydantic
- **Password Strength**: Minimum password length of 8 characters

## Error Handling

The API returns appropriate HTTP status codes:

- `200 OK`: Successful request
- `201 Created`: Resource created successfully
- `400 Bad Request`: Invalid input data
- `401 Unauthorized`: Authentication required or invalid credentials
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

## Development

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black app/
```

### Type Checking

```bash
mypy app/
```

## Acceptance Criteria Status

- [x] Register with email/password stores hashed password
- [x] Login returns JWTs (access + refresh) as httpOnly cookies
- [x] Refresh endpoint issues new access token
- [x] GitHub OAuth redirects, exchanges code, and issues JWTs
- [x] All endpoints return proper error codes for invalid data

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `DATABASE_URL` | PostgreSQL connection string | Yes |
| `SECRET_KEY` | Secret key for JWT signing | Yes |
| `ALGORITHM` | JWT algorithm (default: HS256) | No |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token expiry (default: 30) | No |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token expiry (default: 7) | No |
| `GITHUB_CLIENT_ID` | GitHub OAuth client ID | Yes |
| `GITHUB_CLIENT_SECRET` | GitHub OAuth client secret | Yes |
| `GITHUB_REDIRECT_URI` | GitHub OAuth redirect URI | Yes |
| `BACKEND_CORS_ORIGINS` | Allowed CORS origins (JSON array) | No |

## License

MIT

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request
