import { useState } from 'react'
import { useDeleteHabit } from '../hooks/useHabits'
import StreakDisplay from './StreakDisplay'
import './HabitCard.css'

export default function HabitCard({ habit }) {
  const [completed, setCompleted] = useState(false)
  const deleteHabit = useDeleteHabit()

  const handleToggle = () => {
    setCompleted(!completed)
    // TODO: Implement daily log API call to mark completion
  }

  const handleDelete = async () => {
    if (window.confirm('Are you sure you want to delete this habit?')) {
      await deleteHabit.mutateAsync(habit.id)
    }
  }

  return (
    <div className={`habit-card ${completed ? 'completed' : ''}`}>
      <div className="habit-header">
        <div className="habit-checkbox">
          <input
            type="checkbox"
            id={`habit-${habit.id}`}
            checked={completed}
            onChange={handleToggle}
          />
          <label htmlFor={`habit-${habit.id}`}>
            <span className="habit-name">{habit.name}</span>
          </label>
        </div>
        <button
          onClick={handleDelete}
          className="delete-button"
          aria-label="Delete habit"
        >
          ×
        </button>
      </div>

      <div className="habit-details">
        <span className="frequency-badge">{habit.frequency}</span>
        {habit.reminder_time && (
          <span className="reminder-time">
            Reminder: {habit.reminder_time}
          </span>
        )}
      </div>

      <StreakDisplay habitId={habit.id} />
    </div>
  )
}
