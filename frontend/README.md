# Habit Tracker Frontend

A modern, responsive React frontend for the Habit Tracker application built with Vite.

## Features

- ✅ **User Authentication**: Login/Register with JWT tokens
- ✅ **Habit Management**: Create, view, and delete habits
- ✅ **Streak Visualization**: View current and longest streaks with calendar display
- ✅ **Habit Completion**: Check off daily habits
- ✅ **AI Nudges**: Notification panel for reminders and encouragement
- ✅ **Responsive Design**: Mobile and desktop optimized
- ✅ **PWA Support**: Service Worker for offline functionality and Web Push

## Tech Stack

- **React 18** - UI library
- **Vite** - Build tool and dev server
- **React Router** - Client-side routing
- **React Query** - Data fetching and caching
- **Axios** - HTTP client
- **Radix UI** - Accessible component primitives
- **date-fns** - Date utilities
- **Vite PWA Plugin** - Progressive Web App support

## Getting Started

### Prerequisites

- Node.js 18+ and npm

### Installation

1. Install dependencies:
   ```bash
   npm install
   ```

2. Create a `.env` file (optional):
   ```bash
   cp .env.example .env
   ```

3. Configure environment variables in `.env`:
   ```
   VITE_API_URL=http://localhost:8000
   ```

### Development

Run the development server:

```bash
npm run dev
```

The app will be available at `http://localhost:3000`

### Build

Build for production:

```bash
npm run build
```

Preview the production build:

```bash
npm run preview
```

## Project Structure

```
frontend/
├── src/
│   ├── components/       # React components
│   │   ├── HabitList.jsx
│   │   ├── HabitCard.jsx
│   │   ├── StreakDisplay.jsx
│   │   ├── AddHabitModal.jsx
│   │   └── NotificationPanel.jsx
│   ├── pages/           # Page components
│   │   ├── LoginPage.jsx
│   │   ├── RegisterPage.jsx
│   │   └── DashboardPage.jsx
│   ├── contexts/        # React contexts
│   │   └── AuthContext.jsx
│   ├── hooks/           # Custom React hooks
│   │   └── useHabits.js
│   ├── services/        # API services
│   │   ├── api.js
│   │   ├── authService.js
│   │   └── habitService.js
│   ├── utils/           # Utility functions
│   ├── App.jsx          # Main app component
│   ├── main.jsx         # Entry point
│   └── index.css        # Global styles
├── public/              # Static assets
├── index.html           # HTML template
├── vite.config.js       # Vite configuration
└── package.json         # Dependencies
```

## Features in Detail

### Authentication

- JWT token-based authentication
- Automatic token refresh on expiration
- Protected routes for authenticated users
- Login and registration pages

### Habit Management

- Create new habits with custom frequency and reminder times
- View all habits in a list
- Delete habits with confirmation
- Mark habits as completed for the day

### Streak Visualization

- Current streak counter
- Longest streak counter
- 7-day calendar view showing completion status
- Visual indicators for completed days

### Notifications

- AI-generated nudges and reminders
- Encouragement messages for maintaining streaks
- Tips and suggestions for habit formation
- Push notification support (via Service Worker)

### Responsive Design

- Mobile-first approach
- Responsive grid layout
- Touch-friendly interactions
- Optimized for all screen sizes

## API Integration

The frontend communicates with the FastAPI backend through:

- **Auth endpoints**: `/auth/login`, `/auth/register`, `/auth/logout`, `/auth/refresh`
- **Habit endpoints**: `/habits` (GET, POST), `/habits/{id}` (GET, PUT, DELETE)

API calls are handled by:
- `api.js` - Axios instance with interceptors
- `authService.js` - Authentication API calls
- `habitService.js` - Habit CRUD operations

## Progressive Web App

The app includes PWA support with:
- Service Worker for offline functionality
- Installable on mobile and desktop
- Caching strategies for API calls
- Web Push notification support

## Future Enhancements

- Daily log API integration for tracking completion
- Streak calculation from backend
- Real AI nudges from backend
- Web Push notification setup
- Edit habit functionality
- Habit statistics and analytics
- Social features (sharing streaks)

## License

MIT
