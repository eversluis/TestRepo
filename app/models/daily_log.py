from sqlalchemy import Column, Integer, Date, Boolean, Text, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.core.database import Base


class DailyLog(Base):
    """Daily log model for tracking habit completion."""

    __tablename__ = "daily_logs"

    id = Column(Integer, primary_key=True, index=True)
    habit_id = Column(Integer, ForeignKey("habits.id", ondelete="CASCADE"), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    completed = Column(Boolean, nullable=False, default=False)
    notes = Column(Text, nullable=True)

    # Relationships
    habit = relationship("Habit", back_populates="daily_logs")

    # Constraints
    __table_args__ = (
        UniqueConstraint('habit_id', 'date', name='uq_habit_date'),
    )
