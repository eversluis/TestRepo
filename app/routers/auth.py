from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from authlib.integrations.starlette_client import OAuth
from app.core.database import get_db
from app.core.config import settings
from app.core.security import verify_token
from app.schemas.user import UserCreate, UserLogin, UserResponse, TokenResponse, RefreshTokenRequest
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["authentication"])

# Initialize OAuth
oauth = OAuth()
oauth.register(
    name='github',
    client_id=settings.GITHUB_CLIENT_ID,
    client_secret=settings.GITHUB_CLIENT_SECRET,
    authorize_url='https://github.com/login/oauth/authorize',
    authorize_params=None,
    access_token_url='https://github.com/login/oauth/access_token',
    access_token_params=None,
    redirect_uri=settings.GITHUB_REDIRECT_URI,
    client_kwargs={'scope': 'user:email'},
)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user with email and password.
    Password is hashed before storage.
    """
    # Check if user already exists
    db_user = AuthService.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Create new user
    try:
        new_user = AuthService.create_user(db=db, user=user)
        return new_user
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user"
        )


@router.post("/login", response_model=TokenResponse)
def login(response: Response, user_credentials: UserLogin, db: Session = Depends(get_db)):
    """
    Authenticate user and return JWT tokens as httpOnly cookies.
    Returns access and refresh tokens.
    """
    # Authenticate user
    user = AuthService.authenticate_user(db, user_credentials.email, user_credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    # Generate tokens
    tokens = AuthService.generate_tokens(user.id)

    # Set httpOnly cookies
    response.set_cookie(
        key="access_token",
        value=tokens["access_token"],
        httponly=True,
        secure=True,  # Set to True in production with HTTPS
        samesite="lax",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
    response.set_cookie(
        key="refresh_token",
        value=tokens["refresh_token"],
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
    )

    return tokens


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(response: Response, refresh_request: RefreshTokenRequest, db: Session = Depends(get_db)):
    """
    Issue a new access token using a valid refresh token.
    """
    # Verify refresh token
    payload = verify_token(refresh_request.refresh_token, token_type="refresh")
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token"
        )

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )

    # Generate new tokens
    tokens = AuthService.generate_tokens(int(user_id))

    # Set new httpOnly cookies
    response.set_cookie(
        key="access_token",
        value=tokens["access_token"],
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

    return tokens


@router.get("/github")
async def github_login(request: Request):
    """
    Initiate GitHub OAuth flow.
    Redirects to GitHub authorization page.
    """
    redirect_uri = settings.GITHUB_REDIRECT_URI
    return await oauth.github.authorize_redirect(request, redirect_uri)


@router.get("/github/callback")
async def github_callback(request: Request, response: Response, db: Session = Depends(get_db)):
    """
    Handle GitHub OAuth callback.
    Exchange authorization code for access token and create/login user.
    """
    try:
        # Get access token from GitHub
        token = await oauth.github.authorize_access_token(request)

        # Get user info from GitHub
        resp = await oauth.github.get('https://api.github.com/user', token=token)
        user_info = resp.json()

        github_id = str(user_info.get('id'))
        email = user_info.get('email')

        # If email is private, fetch from emails endpoint
        if not email:
            resp = await oauth.github.get('https://api.github.com/user/emails', token=token)
            emails = resp.json()
            # Get primary email
            for email_obj in emails:
                if email_obj.get('primary'):
                    email = email_obj.get('email')
                    break

        if not email or not github_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Could not retrieve user information from GitHub"
            )

        # Check if user exists
        user = AuthService.get_user_by_github_id(db, github_id)
        if not user:
            # Check if email is already registered
            user = AuthService.get_user_by_email(db, email)
            if user:
                # Link GitHub account to existing user
                user.github_id = github_id
                db.commit()
            else:
                # Create new user
                user = AuthService.create_github_user(db, email, github_id)

        # Generate tokens
        tokens = AuthService.generate_tokens(user.id)

        # Set httpOnly cookies
        response.set_cookie(
            key="access_token",
            value=tokens["access_token"],
            httponly=True,
            secure=True,
            samesite="lax",
            max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )
        response.set_cookie(
            key="refresh_token",
            value=tokens["refresh_token"],
            httponly=True,
            secure=True,
            samesite="lax",
            max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
        )

        # Redirect to success page or return tokens
        return {
            "message": "Successfully authenticated with GitHub",
            "tokens": tokens
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"GitHub OAuth failed: {str(e)}"
        )


@router.post("/logout")
def logout(response: Response):
    """
    Logout user by clearing httpOnly cookies.
    """
    response.delete_cookie(key="access_token")
    response.delete_cookie(key="refresh_token")
    return {"message": "Successfully logged out"}
