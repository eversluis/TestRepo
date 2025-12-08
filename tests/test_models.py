"""Tests for database models"""
import pytest
from datetime import datetime
from app.models.user import User


class TestUserModel:
    """Tests for User model"""

    def test_create_user_with_password(self, db):
        """Test creating user with password"""
        user = User(email="test@example.com", hashed_password="hashedpass123")
        db.add(user)
        db.commit()
        db.refresh(user)

        assert user.id is not None
        assert user.email == "test@example.com"
        assert user.hashed_password == "hashedpass123"
        assert user.github_id is None
        assert user.is_active is True
        assert isinstance(user.created_at, datetime)

    def test_create_user_with_github(self, db):
        """Test creating user with GitHub OAuth"""
        user = User(email="github@example.com", github_id="12345")
        db.add(user)
        db.commit()
        db.refresh(user)

        assert user.id is not None
        assert user.email == "github@example.com"
        assert user.github_id == "12345"
        assert user.hashed_password is None
        assert user.is_active is True

    def test_user_email_unique(self, db):
        """Test email uniqueness constraint"""
        user1 = User(email="test@example.com", hashed_password="hash1")
        db.add(user1)
        db.commit()

        user2 = User(email="test@example.com", hashed_password="hash2")
        db.add(user2)

        with pytest.raises(Exception):  # Should raise integrity error
            db.commit()

    def test_user_github_id_unique(self, db):
        """Test GitHub ID uniqueness constraint"""
        user1 = User(email="test1@example.com", github_id="12345")
        db.add(user1)
        db.commit()

        user2 = User(email="test2@example.com", github_id="12345")
        db.add(user2)

        with pytest.raises(Exception):  # Should raise integrity error
            db.commit()

    def test_user_is_active_default(self, db):
        """Test is_active defaults to True"""
        user = User(email="test@example.com", hashed_password="hash")
        db.add(user)
        db.commit()
        db.refresh(user)

        assert user.is_active is True

    def test_user_can_be_inactive(self, db):
        """Test user can be set to inactive"""
        user = User(email="test@example.com", hashed_password="hash", is_active=False)
        db.add(user)
        db.commit()
        db.refresh(user)

        assert user.is_active is False

    def test_user_created_at_auto_generated(self, db):
        """Test created_at timestamp is auto-generated"""
        user = User(email="test@example.com", hashed_password="hash")
        db.add(user)
        db.commit()
        db.refresh(user)

        assert user.created_at is not None
        assert isinstance(user.created_at, datetime)

    def test_user_repr(self, db):
        """Test user string representation"""
        user = User(email="test@example.com", hashed_password="hash")
        db.add(user)
        db.commit()
        db.refresh(user)

        repr_str = repr(user)
        assert "User" in repr_str
        assert str(user.id) in repr_str
        assert user.email in repr_str

    def test_user_nullable_password(self, db):
        """Test user can be created without password (OAuth users)"""
        user = User(email="oauth@example.com", hashed_password=None, github_id="99999")
        db.add(user)
        db.commit()
        db.refresh(user)

        assert user.hashed_password is None
        assert user.github_id == "99999"

    def test_user_nullable_github_id(self, db):
        """Test user can be created without GitHub ID (password users)"""
        user = User(email="password@example.com", hashed_password="hash", github_id=None)
        db.add(user)
        db.commit()
        db.refresh(user)

        assert user.github_id is None
        assert user.hashed_password == "hash"

    def test_multiple_users(self, db):
        """Test creating multiple users"""
        user1 = User(email="user1@example.com", hashed_password="hash1")
        user2 = User(email="user2@example.com", hashed_password="hash2")
        user3 = User(email="user3@example.com", github_id="12345")

        db.add(user1)
        db.add(user2)
        db.add(user3)
        db.commit()

        users = db.query(User).all()
        assert len(users) == 3
        assert all(user.is_active for user in users)
