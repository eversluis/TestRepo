# TestRepo

Test repository for Claude workflow automation.

## User Authentication API

FastAPI-based user authentication system with JWT tokens and GitHub OAuth support.

### Features

- ✅ Email/password registration with bcrypt password hashing
- ✅ Login with JWT access and refresh tokens (httpOnly cookies)
- ✅ Token refresh endpoint for seamless authentication
- ✅ GitHub OAuth flow with automatic user creation/linking
- ✅ Proper error handling with appropriate HTTP status codes
- ✅ PostgreSQL database with SQLAlchemy ORM

### Project Structure

```
app/
├── __init__.py
├── main.py                 # FastAPI application entry point
├── core/
│   ├── config.py          # Configuration and settings
│   └── security.py        # Password hashing and JWT utilities
├── models/
│   ├── database.py        # Database connection and session
│   └── user.py            # User database model
├── routes/
│   └── auth.py            # Authentication endpoints
└── schemas/
    └── user.py            # Pydantic schemas for validation
```

### Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. Configure PostgreSQL database:
   - Create a PostgreSQL database
   - Update `DATABASE_URL` in `.env` with your database credentials

4. (Optional) Set up GitHub OAuth:
   - Create a GitHub OAuth App at https://github.com/settings/developers
   - Add `GITHUB_CLIENT_ID` and `GITHUB_CLIENT_SECRET` to `.env`

### Running the Application

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

### API Endpoints

#### Authentication

- `POST /auth/register` - Register new user with email/password
  - Request body: `{"email": "user@example.com", "password": "securepass123"}`
  - Returns: User object
  - Status: 201 Created

- `POST /auth/login` - Login with email/password
  - Request body: `{"email": "user@example.com", "password": "securepass123"}`
  - Returns: JWT tokens (also set as httpOnly cookies)
  - Status: 200 OK

- `POST /auth/refresh` - Refresh access token
  - Requires: refresh_token cookie
  - Returns: New access token
  - Status: 200 OK

- `GET /auth/github` - Initiate GitHub OAuth flow
  - Redirects to GitHub authorization page

- `GET /auth/github/callback` - GitHub OAuth callback
  - Handles OAuth code exchange
  - Returns: JWT tokens and user object
  - Status: 200 OK

- `POST /auth/logout` - Logout user
  - Clears authentication cookies
  - Status: 200 OK

#### Health Check

- `GET /` - API information
- `GET /health` - Health check

### Security Features

- **Password Hashing**: Uses bcrypt via passlib for secure password storage
- **JWT Tokens**:
  - Access tokens expire in 30 minutes
  - Refresh tokens expire in 7 days
  - Tokens include type validation
- **HttpOnly Cookies**: Tokens stored in httpOnly cookies to prevent XSS attacks
- **CORS**: Configurable CORS origins
- **Input Validation**: Pydantic schemas validate all inputs
- **Error Handling**: Proper HTTP status codes for all error scenarios

### Error Responses

The API returns appropriate HTTP status codes:

- `400 Bad Request` - Invalid input data, email already registered
- `401 Unauthorized` - Invalid credentials, expired/invalid tokens
- `403 Forbidden` - Inactive account
- `500 Internal Server Error` - Server errors

### Database Schema

**Users Table:**
- `id` (Integer, Primary Key)
- `email` (String, Unique, Indexed)
- `hashed_password` (String, Nullable for OAuth users)
- `github_id` (String, Unique, Indexed, Nullable)
- `is_active` (Boolean, Default: True)
- `created_at` (DateTime with timezone)
- `updated_at` (DateTime with timezone)

### Configuration

All configuration is managed through environment variables (see `.env.example`):

- **DATABASE_URL**: PostgreSQL connection string
- **SECRET_KEY**: JWT signing key (must be secure in production)
- **ACCESS_TOKEN_EXPIRE_MINUTES**: Access token lifetime
- **REFRESH_TOKEN_EXPIRE_DAYS**: Refresh token lifetime
- **GITHUB_CLIENT_ID**: GitHub OAuth client ID
- **GITHUB_CLIENT_SECRET**: GitHub OAuth client secret
- **GITHUB_REDIRECT_URI**: OAuth callback URL
- **BACKEND_CORS_ORIGINS**: Allowed CORS origins

### Testing

Test the API using the interactive documentation at `/docs` or with curl:

```bash
# Register a new user
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "password123"}'

# Login
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "password123"}' \
  -c cookies.txt

# Refresh token
curl -X POST "http://localhost:8000/auth/refresh" \
  -b cookies.txt \
  -c cookies.txt
```

### Production Considerations

Before deploying to production:

1. ✅ Change `SECRET_KEY` to a long, random string
2. ✅ Set `secure=True` in cookie settings (requires HTTPS)
3. ✅ Use strong database credentials
4. ✅ Enable HTTPS/TLS
5. ✅ Configure proper CORS origins
6. ✅ Set up database backups
7. ✅ Implement rate limiting
8. ✅ Add logging and monitoring
9. ✅ Review and harden security settings

### Dependencies

- **fastapi**: Modern web framework
- **uvicorn**: ASGI server
- **sqlalchemy**: ORM for database operations
- **psycopg2-binary**: PostgreSQL adapter
- **python-jose**: JWT token handling
- **passlib**: Password hashing
- **authlib**: OAuth client
- **pydantic**: Data validation
- **pydantic-settings**: Settings management

### License

This is a test repository for demonstration purposes.
