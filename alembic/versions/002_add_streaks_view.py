"""add streaks view for quick streak queries

Revision ID: 002
Revises: 001
Create Date: 2025-12-08 15:51:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create a view for current streaks
    # This view calculates the current streak for each habit
    op.execute("""
        CREATE VIEW streaks AS
        WITH RECURSIVE date_series AS (
            -- Get the most recent log date for each habit
            SELECT
                habit_id,
                MAX(date) as current_date
            FROM daily_logs
            WHERE completed = true
            GROUP BY habit_id
        ),
        streak_calc AS (
            -- Base case: start with the most recent completed date
            SELECT
                dl.habit_id,
                dl.date,
                1 as streak_length,
                dl.date as streak_start_date
            FROM daily_logs dl
            INNER JOIN date_series ds ON dl.habit_id = ds.habit_id AND dl.date = ds.current_date
            WHERE dl.completed = true

            UNION ALL

            -- Recursive case: look back one day at a time
            SELECT
                sc.habit_id,
                dl.date,
                sc.streak_length + 1,
                dl.date as streak_start_date
            FROM streak_calc sc
            INNER JOIN daily_logs dl ON
                sc.habit_id = dl.habit_id
                AND dl.date = sc.date - INTERVAL '1 day'
            WHERE dl.completed = true
        )
        SELECT
            habit_id,
            MAX(streak_length) as current_streak,
            MIN(streak_start_date) as streak_start_date,
            MAX(date) as streak_end_date
        FROM streak_calc
        GROUP BY habit_id
    """)


def downgrade() -> None:
    # Drop the streaks view
    op.execute("DROP VIEW IF EXISTS streaks")
