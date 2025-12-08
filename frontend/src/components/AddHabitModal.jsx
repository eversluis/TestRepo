import { useState } from 'react'
import { useCreateHabit } from '../hooks/useHabits'
import './AddHabitModal.css'

export default function AddHabitModal({ onClose }) {
  const [name, setName] = useState('')
  const [frequency, setFrequency] = useState('daily')
  const [targetDays, setTargetDays] = useState(7)
  const [reminderTime, setReminderTime] = useState('')
  const [error, setError] = useState('')

  const createHabit = useCreateHabit()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    try {
      await createHabit.mutateAsync({
        name,
        frequency,
        target_days: targetDays,
        reminder_time: reminderTime || null,
      })
      onClose()
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create habit')
    }
  }

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Add New Habit</h2>
          <button onClick={onClose} className="close-button">
            ×
          </button>
        </div>

        <form onSubmit={handleSubmit}>
          {error && <div className="error-message">{error}</div>}

          <div className="form-group">
            <label htmlFor="name">Habit Name</label>
            <input
              id="name"
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
              placeholder="e.g., Morning Exercise"
            />
          </div>

          <div className="form-group">
            <label htmlFor="frequency">Frequency</label>
            <select
              id="frequency"
              value={frequency}
              onChange={(e) => setFrequency(e.target.value)}
            >
              <option value="daily">Daily</option>
              <option value="weekly">Weekly</option>
              <option value="custom">Custom</option>
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="target-days">Target Days (per week)</label>
            <input
              id="target-days"
              type="number"
              value={targetDays}
              onChange={(e) => setTargetDays(parseInt(e.target.value))}
              min="1"
              max="7"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="reminder-time">Reminder Time (optional)</label>
            <input
              id="reminder-time"
              type="time"
              value={reminderTime}
              onChange={(e) => setReminderTime(e.target.value)}
            />
          </div>

          <div className="modal-actions">
            <button type="button" onClick={onClose} className="secondary">
              Cancel
            </button>
            <button type="submit" disabled={createHabit.isPending}>
              {createHabit.isPending ? 'Creating...' : 'Create Habit'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
