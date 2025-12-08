from pydantic import BaseModel, Field
from datetime import datetime, time
from typing import Optional


class HabitBase(BaseModel):
    """Base habit schema."""
    name: str = Field(..., min_length=1, max_length=255, description="Habit name")
    frequency: str = Field(..., description="Habit frequency (e.g., 'daily', 'weekly', 'custom')")
    target_days: int = Field(default=7, ge=1, description="Target days per week/month")
    reminder_time: Optional[time] = Field(None, description="Optional reminder time")


class HabitCreate(HabitBase):
    """Schema for creating a habit."""
    pass


class HabitUpdate(BaseModel):
    """Schema for updating a habit. All fields are optional."""
    name: Optional[str] = Field(None, min_length=1, max_length=255, description="Habit name")
    frequency: Optional[str] = Field(None, description="Habit frequency")
    target_days: Optional[int] = Field(None, ge=1, description="Target days per week/month")
    reminder_time: Optional[time] = Field(None, description="Optional reminder time")


class HabitResponse(HabitBase):
    """Schema for habit response."""
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True
