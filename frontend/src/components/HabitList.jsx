import HabitCard from './HabitCard'
import './HabitList.css'

export default function HabitList({ habits }) {
  if (!habits || habits.length === 0) {
    return (
      <div className="empty-state">
        <p>No habits yet. Create your first habit to get started!</p>
      </div>
    )
  }

  return (
    <div className="habit-list">
      {habits.map((habit) => (
        <HabitCard key={habit.id} habit={habit} />
      ))}
    </div>
  )
}
