from sqlalchemy import Column, Integer, String, DateTime, Time, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Habit(Base):
    """Habit model for tracking user habits."""

    __tablename__ = "habits"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    frequency = Column(String(50), nullable=False)  # e.g., "daily", "weekly", "custom"
    target_days = Column(Integer, nullable=False, default=7)  # target days per week/month
    reminder_time = Column(Time, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="habits")
    daily_logs = relationship("DailyLog", back_populates="habit", cascade="all, delete-orphan")
