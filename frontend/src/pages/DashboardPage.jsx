import { useState } from 'react'
import { useAuth } from '../contexts/AuthContext'
import { useHabits } from '../hooks/useHabits'
import HabitList from '../components/HabitList'
import AddHabitModal from '../components/AddHabitModal'
import NotificationPanel from '../components/NotificationPanel'
import './DashboardPage.css'

export default function DashboardPage() {
  const { logout } = useAuth()
  const { data: habits, isLoading, error } = useHabits()
  const [showAddModal, setShowAddModal] = useState(false)

  const handleLogout = async () => {
    await logout()
  }

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <div className="header-content">
          <h1>Habit Tracker</h1>
          <button onClick={handleLogout} className="secondary">
            Logout
          </button>
        </div>
      </header>

      <main className="dashboard-main">
        <div className="dashboard-grid">
          <div className="main-content">
            <div className="section-header">
              <h2>Today's Habits</h2>
              <button onClick={() => setShowAddModal(true)}>Add Habit</button>
            </div>

            {isLoading && <div className="loading-state">Loading habits...</div>}

            {error && (
              <div className="error-state">
                Failed to load habits. Please try again.
              </div>
            )}

            {habits && <HabitList habits={habits} />}
          </div>

          <aside className="sidebar">
            <NotificationPanel />
          </aside>
        </div>
      </main>

      {showAddModal && (
        <AddHabitModal onClose={() => setShowAddModal(false)} />
      )}
    </div>
  )
}
