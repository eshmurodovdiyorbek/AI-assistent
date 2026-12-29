# Diyorbek AI Frontend

React + Vite frontend for the FastAPI backend in the `backend/` folder.

## 1. Requirements

- Node.js and npm
- FastAPI backend running at `http://127.0.0.1:8000`
- A user account created in the backend

## 2. Setup

From this `frontend/` folder:

```bash
npm install
```

Create `.env` next to `package.json`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

Start the frontend:

```bash
npm run dev
```

Open the URL shown by Vite (normally `http://localhost:5173`).

Start the backend separately from the project root:

```bash
uvicorn backend.main:app --reload
```

The backend must allow the frontend origins in FastAPI CORS:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 3. Project map

```text
src/
├── App.jsx                         # Main application shell, page navigation and API data loading
├── main.jsx                        # React entry point; wraps App with AuthProvider
├── index.css                       # Global/base styles
├── App.css                         # Main workspace layout and shared shell styles
├── context/
│   └── AuthContext.jsx              # Login state, current user, login/logout/register functions
├── services/
│   ├── api.js                       # Shared HTTP client, JWT header, refresh-token handling
│   ├── authService.js               # Register, verify phone, login, logout and profile calls
│   ├── assistantService.js          # Assistant chat endpoint
│   ├── taskService.js               # Task CRUD endpoints
│   ├── noteService.js               # Note CRUD endpoints
│   ├── calendarService.js            # Calendar event endpoints
│   ├── integrationService.js        # Connected accounts and Gmail OAuth start
│   ├── cameraService.js              # Camera create/list/stream/image-analysis endpoints
│   ├── notificationService.js       # Notification list/read/delete endpoints
│   └── userService.js                # User profile endpoint helpers
└── components/
    ├── auth/
    │   ├── AuthPage.jsx              # Login, registration and phone OTP screens
    │   └── AuthPage.css              # Auth screens styling
    ├── assistant/
    │   ├── AssistantPanel.jsx        # Chat, microphone, browser speech synthesis and camera capture UI
    │   └── AssistantPanel.css        # Chat/robot styling
    ├── sidebar/
    │   ├── Sidebar.jsx               # Workspace navigation and account shortcut
    │   ├── SidebarItem.jsx           # One sidebar navigation row
    │   └── Sidebar.css               # Sidebar styling
    ├── dashboard/
    │   ├── RightPanel.jsx             # Chat overview panel
    │   └── RightPanel.css             # Overview panel styling
    ├── camera/
    │   ├── CameraManager.jsx          # Registered cameras, stream-session controls and image analysis
    │   ├── CameraManager.css          # Camera management styling
    │   ├── CameraCapture.jsx          # Browser webcam capture widget
    │   ├── CameraCapture.css          # Webcam widget styling
    └── pages/
        ├── WorkspacePages.jsx         # Dashboard, tasks, notes, calendar, integrations, notifications, settings screens
        └── WorkspacePages.css         # Workspace page styling
```

## 4. Frontend → Backend endpoint map

| Frontend feature | Backend endpoint |
|---|---|
| Register | `POST /api/v1/auth/register` |
| Verify phone | `POST /api/v1/auth/verify-phone` |
| Resend OTP | `POST /api/v1/auth/resend-otp` |
| Login | `POST /api/v1/auth/login` |
| Refresh token | `POST /api/v1/auth/refresh` |
| Logout | `POST /api/v1/auth/logout` |
| Profile | `GET/PATCH /api/v1/users/me` |
| Assistant chat | `POST /api/v1/assistant/chat` |
| Tasks | `GET/POST /api/v1/tasks/`, `PATCH/DELETE /api/v1/tasks/{id}` |
| Notes | `GET/POST /api/v1/notes/`, `PATCH/DELETE /api/v1/notes/{id}` |
| Calendar | `GET/POST /api/v1/calendar/`, `PATCH/DELETE /api/v1/calendar/{id}` |
| Integrations | `GET /api/v1/integrations/`, `DELETE /api/v1/integrations/{platform}` |
| Gmail OAuth | `GET /api/v1/integrations/gmail/authorize` |
| Cameras | `GET/POST /api/v1/cameras/`, `DELETE /api/v1/cameras/{id}` |
| Camera stream session | `POST /api/v1/cameras/{id}/stream/start` and `/stop` |
| Camera image analysis | `POST /api/v1/cameras/{id}/analyze` (multipart image field) |
| Notifications | `GET /api/v1/notifications/`, read and delete endpoints |

## 5. Architecture diagram

```mermaid
flowchart TD
    U[User in browser] --> R[React App.jsx]
    R --> C[AuthContext.jsx]
    C --> A[AuthPage.jsx]
    R --> P[Workspace pages]
    P --> S[services/*.js]
    A --> AS[authService.js]
    R --> CH[assistantService.js]
    S --> API[api.js: HTTP + JWT + refresh]
    AS --> API
    CH --> API
    API --> F[FastAPI /api/v1]
    F --> AU[Auth and Users routers]
    F --> TA[Tasks router]
    F --> NO[Notes router]
    F --> CA[Calendar router]
    F --> IN[Integrations router]
    F --> CAM[Camera router]
    F --> AI[Assistant router]
    AI --> SUP[SupervisorAgent]
    SUP --> AG[Gmail / Task / Calendar / Note / Integration / other agents]
    AU --> DB[(PostgreSQL)]
    TA --> DB
    NO --> DB
    CA --> DB
    IN --> DB
    CAM --> DB
    AI --> DB
```

## 6. Current integration boundaries

- The UI calls only endpoints present in the supplied backend archive.
- Gmail OAuth is started by the backend. The current callback returns a JSON response on the backend URL; after successful Google consent, return to the frontend and refresh the integrations list.
- Other providers currently use the backend's generic access-token connection endpoint. Provider-specific OAuth authorize/callback flows are not present in the supplied backend.
- The camera API currently stores camera records, creates stream-session state and accepts image frames for analysis. It does not yet provide a browser-playable live WebRTC/RTSP stream.
- PendingAction model/service/executor exist in the backend source, but there is no pending-action API router in the supplied backend. Therefore this frontend does not pretend that approval buttons are live yet.
- Registration requires a working SMS provider. If Eskiz credentials are not configured in the backend, registration/OTP delivery will return an error until SMS is configured.
- The browser voice controls use Web Speech APIs. Support and Uzbek language recognition depend on the browser.

## 7. Security notes

- Access and refresh tokens are currently held in `localStorage` because the supplied backend returns them in JSON. For production, prefer secure HttpOnly cookies and appropriate CSRF protections.
- Provider access tokens entered in the integrations form are sent to the backend and are not saved by the frontend.
- Do not commit `.env` to Git. The Vite `VITE_` variables are public to the browser and must never contain secrets.
