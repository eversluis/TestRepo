from typing import Optional
from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserCreate
from app.core.security import get_password_hash, verify_password, create_access_token, create_refresh_token


class AuthService:
    """Service for handling authentication operations."""

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """Get user by email."""
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def get_user_by_github_id(db: Session, github_id: str) -> Optional[User]:
        """Get user by GitHub ID."""
        return db.query(User).filter(User.github_id == github_id).first()

    @staticmethod
    def create_user(db: Session, user: UserCreate) -> User:
        """Create a new user with hashed password."""
        hashed_password = get_password_hash(user.password)
        db_user = User(
            email=user.email,
            hashed_password=hashed_password
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def create_github_user(db: Session, email: str, github_id: str) -> User:
        """Create a new user from GitHub OAuth."""
        db_user = User(
            email=email,
            github_id=github_id
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
        """Authenticate a user with email and password."""
        user = AuthService.get_user_by_email(db, email)
        if not user:
            return None
        if not user.hashed_password:
            return None  # OAuth-only user
        if not verify_password(password, user.hashed_password):
            return None
        return user

    @staticmethod
    def generate_tokens(user_id: int) -> dict:
        """Generate access and refresh tokens for a user."""
        token_data = {"sub": str(user_id)}
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
