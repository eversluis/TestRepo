# Database Migrations

This directory contains Alembic database migrations for the habit tracking application.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Ensure your `.env` file has the correct `DATABASE_URL` set.

## Common Commands

### Create a new migration
```bash
alembic revision --autogenerate -m "description of changes"
```

### Apply migrations
```bash
alembic upgrade head
```

### Rollback one migration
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

## Initial Migration

The initial migration (`001_initial_habits_schema.py`) creates:
- `habits` table: Stores user habits with frequency, target days, and reminder settings
- `daily_logs` table: Tracks daily completion of habits with notes
- `streaks` table: Materialized table for quick streak queries

## Database Schema

### habits
- `id`: Primary key
- `user_id`: Foreign key to users table (CASCADE delete)
- `name`: Habit name (max 255 chars)
- `frequency`: Frequency type (daily, weekly, custom)
- `target_days`: Target days per period (default: 7)
- `reminder_time`: Optional reminder time
- `created_at`: Timestamp of creation

### daily_logs
- `id`: Primary key
- `habit_id`: Foreign key to habits table (CASCADE delete)
- `date`: Date of the log entry
- `completed`: Boolean indicating if habit was completed
- `notes`: Optional text notes
- **Unique constraint**: (habit_id, date) - one log per habit per day

### streaks
- `id`: Primary key
- `habit_id`: Unique foreign reference to habit
- `current_streak`: Current consecutive days
- `longest_streak`: Longest streak ever achieved
- `last_completed_date`: Last date habit was completed
