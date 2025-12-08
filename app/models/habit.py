from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Date, Boolean, Text, Time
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
    target_days = Column(Integer, nullable=False)  # Number of days per week/month target
    reminder_time = Column(Time, nullable=True)  # Optional reminder time
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="habits")
    daily_logs = relationship("DailyLog", back_populates="habit", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Habit(id={self.id}, name='{self.name}', user_id={self.user_id})>"


class DailyLog(Base):
    """Daily log model for tracking habit completion."""

    __tablename__ = "daily_logs"

    id = Column(Integer, primary_key=True, index=True)
    habit_id = Column(Integer, ForeignKey("habits.id", ondelete="CASCADE"), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    completed = Column(Boolean, default=False, nullable=False)
    notes = Column(Text, nullable=True)

    # Relationships
    habit = relationship("Habit", back_populates="daily_logs")

    def __repr__(self):
        return f"<DailyLog(id={self.id}, habit_id={self.habit_id}, date={self.date}, completed={self.completed})>"

    # Unique constraint to ensure one log per habit per date
    __table_args__ = (
        {"sqlite_autoincrement": True},
    )
