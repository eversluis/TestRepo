from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from authlib.integrations.starlette_client import OAuth

from app.database import get_db
from app.models import User
from app.schemas import UserRegister, UserLogin, Token, UserResponse, ErrorResponse
from app.security import hash_password, verify_password, create_access_token, create_refresh_token, verify_token
from app.config import settings


router = APIRouter(prefix="/auth", tags=["authentication"])

# GitHub OAuth setup
oauth = OAuth()
oauth.register(
    name="github",
    client_id=settings.github_client_id,
    client_secret=settings.github_client_secret,
    authorize_url="https://github.com/login/oauth/authorize",
    authorize_params=None,
    access_token_url="https://github.com/login/oauth/access_token",
    access_token_params=None,
    redirect_uri=settings.github_redirect_uri,
    client_kwargs={"scope": "user:email"},
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Email already registered"},
        422: {"model": ErrorResponse, "description": "Invalid input data"},
    }
)
async def register(user_data: UserRegister, db: AsyncSession = Depends(get_db)):
    """
    Register a new user with email and password.

    - **email**: Valid email address
    - **password**: Password (minimum 8 characters)

    Returns the created user object.
    """
    # Check if user already exists
    result = await db.execute(select(User).where(User.email == user_data.email))
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Create new user with hashed password
    hashed_password = hash_password(user_data.password)
    new_user = User(
        email=user_data.email,
        hashed_password=hashed_password,
        is_active=True,
        is_verified=False
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return new_user


@router.post(
    "/login",
    response_model=Token,
    responses={
        401: {"model": ErrorResponse, "description": "Invalid credentials"},
        422: {"model": ErrorResponse, "description": "Invalid input data"},
    }
)
async def login(user_credentials: UserLogin, response: Response, db: AsyncSession = Depends(get_db)):
    """
    Login with email and password, returns JWT tokens as httpOnly cookies.

    - **email**: User's email address
    - **password**: User's password

    Returns access and refresh tokens set as httpOnly cookies.
    """
    # Find user by email
    result = await db.execute(select(User).where(User.email == user_credentials.email))
    user = result.scalar_one_or_none()

    if not user or not user.hashed_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # Verify password
    if not verify_password(user_credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is inactive"
        )

    # Create tokens
    access_token = create_access_token({"sub": user.email})
    refresh_token = create_refresh_token({"sub": user.email})

    # Set httpOnly cookies
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=settings.access_token_expire_minutes * 60
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=settings.refresh_token_expire_days * 24 * 60 * 60
    )

    return Token(access_token=access_token, refresh_token=refresh_token)


@router.post(
    "/refresh",
    response_model=Token,
    responses={
        401: {"model": ErrorResponse, "description": "Invalid or expired refresh token"},
    }
)
async def refresh_token(request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    """
    Refresh access token using a valid refresh token.

    Reads the refresh token from httpOnly cookie and issues a new access token.
    """
    refresh_token = request.cookies.get("refresh_token")

    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token not found"
        )

    # Verify refresh token
    payload = verify_token(refresh_token, token_type="refresh")
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token"
        )

    email = payload.get("sub")
    if not email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )

    # Verify user still exists and is active
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )

    # Create new access token
    new_access_token = create_access_token({"sub": email})

    # Set new access token cookie
    response.set_cookie(
        key="access_token",
        value=new_access_token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=settings.access_token_expire_minutes * 60
    )

    return Token(access_token=new_access_token, refresh_token=refresh_token)


@router.get("/github")
async def github_login(request: Request):
    """
    Initiate GitHub OAuth flow.

    Redirects to GitHub authorization page.
    """
    redirect_uri = settings.github_redirect_uri
    return await oauth.github.authorize_redirect(request, redirect_uri)


@router.get(
    "/github/callback",
    responses={
        400: {"model": ErrorResponse, "description": "OAuth error"},
        401: {"model": ErrorResponse, "description": "Failed to get user info"},
    }
)
async def github_callback(request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    """
    GitHub OAuth callback handler.

    Exchanges authorization code for access token, retrieves user info,
    and issues JWT tokens.
    """
    try:
        token = await oauth.github.authorize_access_token(request)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"OAuth error: {str(e)}"
        )

    # Get user info from GitHub
    user_info = token.get("userinfo")
    if not user_info:
        # Fetch user info manually if not in token
        import httpx
        async with httpx.AsyncClient() as client:
            headers = {"Authorization": f"Bearer {token['access_token']}"}
            resp = await client.get("https://api.github.com/user", headers=headers)
            if resp.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Failed to fetch user info from GitHub"
                )
            user_info = resp.json()

            # Get user email if not in profile
            if not user_info.get("email"):
                email_resp = await client.get("https://api.github.com/user/emails", headers=headers)
                if email_resp.status_code == 200:
                    emails = email_resp.json()
                    primary_email = next((e for e in emails if e["primary"]), None)
                    if primary_email:
                        user_info["email"] = primary_email["email"]

    github_id = str(user_info.get("id"))
    email = user_info.get("email")

    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email not provided by GitHub"
        )

    # Check if user exists by GitHub ID or email
    result = await db.execute(
        select(User).where((User.github_id == github_id) | (User.email == email))
    )
    user = result.scalar_one_or_none()

    if user:
        # Update GitHub ID if not set
        if not user.github_id:
            user.github_id = github_id
            await db.commit()
            await db.refresh(user)
    else:
        # Create new user
        user = User(
            email=email,
            github_id=github_id,
            is_active=True,
            is_verified=True  # Auto-verify GitHub users
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

    # Create tokens
    access_token = create_access_token({"sub": user.email})
    refresh_token = create_refresh_token({"sub": user.email})

    # Set httpOnly cookies
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=settings.access_token_expire_minutes * 60
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=settings.refresh_token_expire_days * 24 * 60 * 60
    )

    # Redirect to success page or return tokens
    return {"message": "Successfully authenticated with GitHub", "user": UserResponse.from_orm(user)}


@router.post("/logout")
async def logout(response: Response):
    """
    Logout user by clearing authentication cookies.
    """
    response.delete_cookie(key="access_token")
    response.delete_cookie(key="refresh_token")
    return {"message": "Successfully logged out"}
