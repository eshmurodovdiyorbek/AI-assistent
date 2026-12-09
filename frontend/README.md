# Diyorbek AI — Frontend

React + Vite frontend for the Diyorbek AI personal assistant workspace.

## Requirements
- Node.js 20.19+ or 22.12+
- npm

## Run locally

```bash
npm install
npm run dev
```

Open the local URL printed by Vite (usually http://localhost:5173).

## Production build

```bash
npm run build
npm run preview
```

## Current frontend features
- Responsive dark AI workspace layout
- Sidebar navigation: Chat, Dashboard, Tasks, Calendar, Notes, Integrations, Settings
- Animated full-body robot assistant with idle, listening, thinking and speaking states
- Text conversation UI and quick prompt buttons
- Browser speech recognition and speech synthesis (browser/language support varies)
- In-session task and note management
- Dashboard overview widgets

## Important
This is a frontend-only preview. Chat replies are demo responses; no FastAPI, database, authentication, or AI model is connected yet. Tasks and notes are kept in React state and are not persisted after a page reload. The microphone feature requires browser support and microphone permission; Chrome is recommended.
