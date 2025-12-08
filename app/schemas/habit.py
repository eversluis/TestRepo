from pydantic import BaseModel, Field
from datetime import datetime, date
from typing import Optional


class HabitBase(BaseModel):
    """Base habit schema."""
    name: str
    description: Optional[str] = None


class HabitCreate(HabitBase):
    """Schema for habit creation."""
    pass


class HabitResponse(HabitBase):
    """Schema for habit response."""
    id: int
    user_id: int
    current_streak: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class DailyLogCreate(BaseModel):
    """Schema for creating/updating a daily log."""
    completed: bool = True
    notes: Optional[str] = None


class DailyLogResponse(BaseModel):
    """Schema for daily log response."""
    id: int
    habit_id: int
    date: date
    completed: bool
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class LogHabitResponse(BaseModel):
    """Schema for log habit response with streak."""
    log: DailyLogResponse
    current_streak: int
    message: str
