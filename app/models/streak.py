from sqlalchemy import text
from sqlalchemy.orm import Session
from typing import Dict, Optional


class StreakQuery:
    """Helper class for querying habit streaks.

    The streaks view provides quick access to current streak information
    for each habit without needing to calculate it on every request.
    """

    @staticmethod
    def get_current_streak(db: Session, habit_id: int) -> Optional[Dict]:
        """Get the current streak for a specific habit.

        Args:
            db: Database session
            habit_id: The habit ID to query

        Returns:
            Dictionary with streak information or None if no streak exists
            {
                'habit_id': int,
                'current_streak': int,
                'streak_start_date': date,
                'streak_end_date': date
            }
        """
        query = text("""
            SELECT
                habit_id,
                current_streak,
                streak_start_date,
                streak_end_date
            FROM streaks
            WHERE habit_id = :habit_id
        """)

        result = db.execute(query, {"habit_id": habit_id}).fetchone()

        if result:
            return {
                "habit_id": result[0],
                "current_streak": result[1],
                "streak_start_date": result[2],
                "streak_end_date": result[3]
            }
        return None

    @staticmethod
    def get_all_streaks_for_user(db: Session, user_id: int) -> list[Dict]:
        """Get current streaks for all habits belonging to a user.

        Args:
            db: Database session
            user_id: The user ID to query

        Returns:
            List of dictionaries with streak information for each habit
        """
        query = text("""
            SELECT
                s.habit_id,
                s.current_streak,
                s.streak_start_date,
                s.streak_end_date,
                h.name as habit_name
            FROM streaks s
            INNER JOIN habits h ON s.habit_id = h.id
            WHERE h.user_id = :user_id
            ORDER BY s.current_streak DESC
        """)

        results = db.execute(query, {"user_id": user_id}).fetchall()

        return [
            {
                "habit_id": row[0],
                "current_streak": row[1],
                "streak_start_date": row[2],
                "streak_end_date": row[3],
                "habit_name": row[4]
            }
            for row in results
        ]

    @staticmethod
    def calculate_streak_manually(db: Session, habit_id: int) -> int:
        """Manually calculate the current streak for a habit.

        This is useful for validation or when the view is not available.
        Counts consecutive days backwards from the most recent completion.

        Args:
            db: Database session
            habit_id: The habit ID to calculate streak for

        Returns:
            The current streak count (number of consecutive days)
        """
        from app.models.habit import DailyLog
        from datetime import date, timedelta

        # Get all completed logs for this habit, ordered by date descending
        logs = db.query(DailyLog).filter(
            DailyLog.habit_id == habit_id,
            DailyLog.completed == True
        ).order_by(DailyLog.date.desc()).all()

        if not logs:
            return 0

        streak = 1
        current_date = logs[0].date

        # Check each previous day
        for log in logs[1:]:
            expected_date = current_date - timedelta(days=1)
            if log.date == expected_date:
                streak += 1
                current_date = log.date
            else:
                # Gap in streak, stop counting
                break

        return streak
