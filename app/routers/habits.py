from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import date
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.habit import DailyLogCreate, LogHabitResponse, DailyLogResponse
from app.services.habit_service import HabitService

router = APIRouter(prefix="/habits", tags=["habits"])


@router.post("/{id}/log", response_model=LogHabitResponse, status_code=status.HTTP_200_OK)
def log_habit(
    id: int,
    log_data: DailyLogCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create or update today's log for a habit.

    This endpoint is idempotent - multiple calls on the same day will update the same record.
    Returns the current streak after logging.

    **Authentication required.**
    """
    # Check if habit exists and belongs to the user
    habit = HabitService.get_habit_by_id(db, habit_id=id, user_id=current_user.id)
    if not habit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habit not found or you don't have permission to access it"
        )

    # Create or update the log for today
    today = date.today()
    daily_log = HabitService.create_or_update_log(
        db=db,
        habit_id=id,
        log_date=today,
        log_data=log_data
    )

    # Update the habit's streak
    updated_habit = HabitService.update_habit_streak(db, habit)

    # Determine message based on whether this was a create or update
    existing_log = HabitService.get_daily_log(db, id, today)
    is_update = existing_log is not None and existing_log.id == daily_log.id

    message = "Habit log updated successfully" if is_update else "Habit logged successfully"

    return LogHabitResponse(
        log=DailyLogResponse(
            id=daily_log.id,
            habit_id=daily_log.habit_id,
            date=daily_log.date,
            completed=daily_log.completed,
            notes=daily_log.notes,
            created_at=daily_log.created_at
        ),
        current_streak=updated_habit.current_streak,
        message=message
    )
