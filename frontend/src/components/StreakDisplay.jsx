import './StreakDisplay.css'

export default function StreakDisplay({ habitId }) {
  // TODO: Fetch actual streak data from API
  const currentStreak = 0
  const longestStreak = 0

  // Generate last 7 days for visual display
  const last7Days = Array.from({ length: 7 }, (_, i) => {
    const date = new Date()
    date.setDate(date.getDate() - (6 - i))
    return {
      date,
      completed: false, // TODO: Get from API
    }
  })

  return (
    <div className="streak-display">
      <div className="streak-stats">
        <div className="stat">
          <span className="stat-value">{currentStreak}</span>
          <span className="stat-label">Current Streak</span>
        </div>
        <div className="stat">
          <span className="stat-value">{longestStreak}</span>
          <span className="stat-label">Longest Streak</span>
        </div>
      </div>

      <div className="streak-calendar">
        {last7Days.map((day, index) => (
          <div
            key={index}
            className={`day-box ${day.completed ? 'completed' : ''}`}
            title={day.date.toLocaleDateString()}
          >
            <span className="day-name">
              {day.date.toLocaleDateString('en-US', { weekday: 'short' })[0]}
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}
