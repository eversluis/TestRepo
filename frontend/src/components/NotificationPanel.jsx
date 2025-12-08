import './NotificationPanel.css'

export default function NotificationPanel() {
  // TODO: Fetch actual AI nudges from API
  const notifications = [
    {
      id: 1,
      type: 'reminder',
      message: "Don't forget your morning exercise!",
      time: '2 hours ago',
    },
    {
      id: 2,
      type: 'encouragement',
      message: "You're on a 3-day streak! Keep it going!",
      time: '1 day ago',
    },
    {
      id: 3,
      type: 'tip',
      message: 'Try breaking down larger habits into smaller steps.',
      time: '2 days ago',
    },
  ]

  return (
    <div className="notification-panel">
      <h3>AI Nudges & Notifications</h3>

      {notifications.length === 0 ? (
        <div className="empty-notifications">
          <p>No notifications yet</p>
        </div>
      ) : (
        <div className="notification-list">
          {notifications.map((notification) => (
            <div key={notification.id} className={`notification ${notification.type}`}>
              <div className="notification-icon">
                {notification.type === 'reminder' && '⏰'}
                {notification.type === 'encouragement' && '🎉'}
                {notification.type === 'tip' && '💡'}
              </div>
              <div className="notification-content">
                <p className="notification-message">{notification.message}</p>
                <span className="notification-time">{notification.time}</span>
              </div>
            </div>
          ))}
        </div>
      )}

      <div className="notification-settings">
        <button className="secondary" style={{ width: '100%', fontSize: '0.875rem' }}>
          Enable Push Notifications
        </button>
      </div>
    </div>
  )
}
