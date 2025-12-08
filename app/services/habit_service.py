from typing import Optional
from datetime import date, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models.habit import Habit, DailyLog
from app.schemas.habit import DailyLogCreate


class HabitService:
    """Service for handling habit operations."""

    @staticmethod
    def get_habit_by_id(db: Session, habit_id: int, user_id: int) -> Optional[Habit]:
        """Get habit by ID, ensuring it belongs to the user."""
        return db.query(Habit).filter(
            and_(Habit.id == habit_id, Habit.user_id == user_id)
        ).first()

    @staticmethod
    def get_daily_log(db: Session, habit_id: int, log_date: date) -> Optional[DailyLog]:
        """Get daily log for a specific habit and date."""
        return db.query(DailyLog).filter(
            and_(DailyLog.habit_id == habit_id, DailyLog.date == log_date)
        ).first()

    @staticmethod
    def create_or_update_log(
        db: Session,
        habit_id: int,
        log_date: date,
        log_data: DailyLogCreate
    ) -> DailyLog:
        """
        Create or update a daily log for a habit.
        Idempotent operation - multiple calls on same day update the same record.
        """
        # Check if log already exists for this date
        existing_log = HabitService.get_daily_log(db, habit_id, log_date)

        if existing_log:
            # Update existing log
            existing_log.completed = log_data.completed
            existing_log.notes = log_data.notes
            db.commit()
            db.refresh(existing_log)
            return existing_log
        else:
            # Create new log
            new_log = DailyLog(
                habit_id=habit_id,
                date=log_date,
                completed=log_data.completed,
                notes=log_data.notes
            )
            db.add(new_log)
            db.commit()
            db.refresh(new_log)
            return new_log

    @staticmethod
    def calculate_streak(db: Session, habit_id: int) -> int:
        """
        Calculate the current streak for a habit.
        A streak is the number of consecutive days (including today) where the habit was completed.
        """
        today = date.today()

        # Get all completed logs for this habit, ordered by date descending
        logs = db.query(DailyLog).filter(
            and_(DailyLog.habit_id == habit_id, DailyLog.completed == True)
        ).order_by(DailyLog.date.desc()).all()

        if not logs:
            return 0

        # Check if the most recent log is today or yesterday
        most_recent_date = logs[0].date
        if most_recent_date < today - timedelta(days=1):
            # Streak is broken if last completion was more than 1 day ago
            return 0

        # Count consecutive days
        streak = 0
        expected_date = today

        for log in logs:
            if log.date == expected_date:
                streak += 1
                expected_date -= timedelta(days=1)
            elif log.date == expected_date - timedelta(days=1):
                # Handle case where today hasn't been logged yet
                expected_date = log.date
                streak += 1
                expected_date -= timedelta(days=1)
            else:
                # Gap found, break
                break

        return streak

    @staticmethod
    def update_habit_streak(db: Session, habit: Habit) -> Habit:
        """Update the current_streak field for a habit."""
        streak = HabitService.calculate_streak(db, habit.id)
        habit.current_streak = streak
        db.commit()
        db.refresh(habit)
        return habit
