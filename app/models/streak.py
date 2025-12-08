from sqlalchemy import Column, Integer, Date, select, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Streak(Base):
    """
    Materialized view for habit streaks.

    This table will be populated by a database view or updated periodically
    to provide quick access to current streak information.
    """

    __tablename__ = "streaks"

    id = Column(Integer, primary_key=True, index=True)
    habit_id = Column(Integer, nullable=False, index=True, unique=True)
    current_streak = Column(Integer, nullable=False, default=0)
    longest_streak = Column(Integer, nullable=False, default=0)
    last_completed_date = Column(Date, nullable=True)

    # Note: This is designed as a materialized table that should be updated
    # when daily_logs are created/updated. In production, this could be:
    # 1. A PostgreSQL materialized view (refreshed periodically)
    # 2. A regular table updated via triggers
    # 3. A table updated via application logic
