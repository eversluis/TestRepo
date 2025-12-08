# Database Migrations with Alembic

This directory contains Alembic migration scripts for managing the database schema.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure your database URL in `.env`:
```
DATABASE_URL=postgresql://user:password@localhost/dbname
```

## Running Migrations

### Upgrade to latest version
```bash
alembic upgrade head
```

### Downgrade one revision
```bash
alembic downgrade -1
```

### View migration history
```bash
alembic history
```

### View current version
```bash
alembic current
```

## Creating New Migrations

### Auto-generate migration from model changes
```bash
alembic revision --autogenerate -m "description of changes"
```

### Create empty migration
```bash
alembic revision -m "description of changes"
```

## Database Schema

### Tables

#### users
- User authentication and profile information
- Referenced by habits table

#### habits
- **id**: Primary key
- **user_id**: Foreign key to users table (CASCADE delete)
- **name**: Habit name (max 255 chars)
- **frequency**: Frequency type (e.g., "daily", "weekly", "custom")
- **target_days**: Target number of days per period
- **reminder_time**: Optional reminder time
- **created_at**: Timestamp of creation

#### daily_logs
- **id**: Primary key
- **habit_id**: Foreign key to habits table (CASCADE delete)
- **date**: Date of the log entry
- **completed**: Boolean flag for completion status
- **notes**: Optional text notes
- **Unique constraint**: (habit_id, date) - one log per habit per day

### Views

#### streaks
A view that calculates current streak information for habits:
- **habit_id**: The habit ID
- **current_streak**: Number of consecutive days in current streak
- **streak_start_date**: Start date of current streak
- **streak_end_date**: End date of current streak (most recent completion)

## Using the Streaks View

The `StreakQuery` helper class in `app/models/streak.py` provides convenient methods:

```python
from app.models import StreakQuery
from app.core.database import get_db

# Get streak for a specific habit
streak = StreakQuery.get_current_streak(db, habit_id=1)

# Get all streaks for a user
user_streaks = StreakQuery.get_all_streaks_for_user(db, user_id=1)

# Manually calculate streak (fallback method)
streak_count = StreakQuery.calculate_streak_manually(db, habit_id=1)
```

## Foreign Key Constraints

All foreign keys use `CASCADE` delete to maintain referential integrity:
- Deleting a user deletes all their habits
- Deleting a habit deletes all its daily logs
