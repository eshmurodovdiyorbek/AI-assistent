
import "./RightPanel.css";

// Integratsiya ikonkalari
function QuickBrandIcon({ brand, label, onClick }) {
  const icons = {
    gmail: (
      <>
        <path fill="#4285f4" d="M5 29V11l4-3 11 9 11-9 4 3v18h-6V15L20 22 11 15v14Z" />
        <path fill="#34a853" d="M5 11 9 8l2 2v19H5Z" />
        <path fill="#ea4335" d="m31 8 4 3v18h-6V10Z" />
        <path fill="#fbbc04" d="m5 11 4-3 11 9-4 3Z" />
        <path fill="#c5221f" d="m20 17 11-9 4 3-15 12Z" />
      </>
    ),

    whatsapp: (
      <>
        <path
          d="M10.1 29.5 12 24.2a11.5 11.5 0 1 1 4.1 4l-6 1.3Z"
          fill="none"
          stroke="#25D366"
          strokeWidth="2.5"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <path
          d="M15.2 13.4c-.5-.5-1.1-.4-1.5.1-.7.8-.8 2-.3 3.2 1.2 2.8 3.6 5.2 6.4 6.3 1.3.6 2.5.4 3.3-.3.5-.4.5-.9.1-1.3l-1.8-1.5c-.4-.3-.8-.3-1.1.1l-.8.9c-1.4-.6-2.6-1.8-3.3-3.1l.8-.9c.3-.4.3-.7 0-1.1Z"
          fill="#25D366"
        />
      </>
    ),

    telegram: (
      <>
        <circle cx="20" cy="20" r="17" fill="#29a9e8" />
        <path d="m8 19 23-9-5.2 21-7.1-6.2-4.1 3.2.9-7.3Z" fill="white" />
        <path d="m15.5 20.7 11-7.4-8.7 10.5" fill="#c9eaff" />
      </>
    ),

    youtube: (
      <>
        <rect x="3" y="9" width="34" height="22" rx="7" fill="#ff0033" />
        <path d="m17 14 10 6-10 6Z" fill="white" />
      </>
    ),

    instagram: (
      <>
        <defs>
          <linearGradient id="quick-instagram-gradient" x1="0" y1="1" x2="1" y2="0">
            <stop stopColor="#ffca45" />
            <stop offset=".5" stopColor="#ed397b" />
            <stop offset="1" stopColor="#7846d8" />
          </linearGradient>
        </defs>
        <rect x="4" y="4" width="32" height="32" rx="10" fill="url(#quick-instagram-gradient)" />
        <rect x="11" y="11" width="18" height="18" rx="6" fill="none" stroke="white" strokeWidth="2.5" />
        <circle cx="20" cy="20" r="4.2" fill="none" stroke="white" strokeWidth="2.5" />
        <circle cx="27" cy="13" r="1.7" fill="white" />
      </>
    ),

    linkedin: (
      <>
        <rect x="4" y="4" width="32" height="32" rx="5" fill="#0a66c2" />
        <path
          fill="white"
          d="M11 16h4v13h-4zm2-6a2.3 2.3 0 1 1 0 4.6 2.3 2.3 0 0 1 0-4.6M18 16h4v1.8c.7-1.3 2-2.2 4.1-2.2 4.1 0 4.9 2.6 4.9 6V29h-4v-6.6c0-1.6 0-3.6-2.2-3.6s-2.6 1.7-2.6 3.5V29h-4Z"
        />
      </>
    ),

    github: (
      <path
        fill="#e8eef8"
        d="M20 3a17 17 0 0 0-5.4 33.1c.9.2 1.2-.4 1.2-.8v-3.1c-4.9 1.1-5.9-2.1-5.9-2.1-.8-1.9-2-2.5-2-2.5-1.6-1.1.1-1.1.1-1.1 1.8.1 2.7 1.8 2.7 1.8 1.6 2.7 4.1 1.9 5.1 1.5.2-1.1.6-1.9 1.1-2.3-3.9-.4-8-2-8-8.6 0-1.9.7-3.4 1.8-4.6-.2-.4-.8-2.2.2-4.5 0 0 1.5-.5 4.7 1.8a16 16 0 0 1 8.6 0c3.2-2.3 4.7-1.8 4.7-1.8 1 2.3.4 4.1.2 4.5 1.1 1.2 1.8 2.7 1.8 4.6 0 6.6-4.1 8.2-8 8.6.6.5 1.2 1.5 1.2 3v4.8c0 .4.3 1 1.2.8A17 17 0 0 0 20 3Z"
      />
    ),

    calendar: (
      <>
        <rect x="5" y="8" width="30" height="28" rx="5" fill="white" />
        <path d="M5 13a5 5 0 0 1 5-5h20a5 5 0 0 1 5 5v5H5Z" fill="#4285f4" />
        <path d="M13 5v7M27 5v7" stroke="#4285f4" strokeWidth="3" strokeLinecap="round" />
        <text x="20" y="31" textAnchor="middle" fontSize="14" fontWeight="700" fill="#4285f4">31</text>
      </>
    ),
  };

  return (
    <button
      className={`quick-brand-icon quick-brand-${brand}`}
      type="button"
      title={label}
      aria-label={label}
      onClick={onClick}
    >
      <svg viewBox="0 0 40 40" aria-hidden="true">
        {icons[brand]}
      </svg>
      <span>{label}</span>
    </button>
  );
}


// O'ng tomondagi panel
function RightPanel({
  onNavigate = () => {},
  userName = "Diyorbek",
  pendingTasks = 0,
  completedTasks = 0,
  savedNotes = 0,
  connectedServices = 0,
}) {
  return (
    <aside className="right-panel">

      <div className="right-panel-heading">
        <h2>Overview</h2>
        <span>Today</span>
      </div>

      {/* Workspace */}
      <section className="right-panel-card workspace-card">

        <div className="workspace-label">
          ✦ YOUR WORKSPACE
        </div>

        <h3>Good to see you, {userName}.</h3>

        <p>
          Your personal assistant is connected and ready to help.
        </p>

        {/* 8 ta integratsiya */}
        <div className="quick-integrations">

          <QuickBrandIcon
            brand="gmail"
            label="Gmail"
            onClick={() => onNavigate("Integrations")}
          />

          <QuickBrandIcon
            brand="whatsapp"
            label="WhatsApp"
            onClick={() => onNavigate("Integrations")}
          />

          <QuickBrandIcon
            brand="telegram"
            label="Telegram"
            onClick={() => onNavigate("Integrations")}
          />

          <QuickBrandIcon
            brand="youtube"
            label="YouTube"
            onClick={() => onNavigate("Integrations")}
          />

          <QuickBrandIcon
            brand="instagram"
            label="Instagram"
            onClick={() => onNavigate("Integrations")}
          />

          <QuickBrandIcon
            brand="linkedin"
            label="LinkedIn"
            onClick={() => onNavigate("Integrations")}
          />

          <QuickBrandIcon
            brand="github"
            label="GitHub"
            onClick={() => onNavigate("Integrations")}
          />

          <QuickBrandIcon
            brand="calendar"
            label="Calendar"
            onClick={() => onNavigate("Integrations")}
          />

        </div>

        <div className="workspace-status">
          <span>Workspace status</span>
          <span className="status-active">● Active</span>
        </div>

      </section>

      {/* Tasks */}
      <section className="right-panel-card">

        <div className="right-panel-card-heading">
          <h3>Tasks</h3>
          <button onClick={() => onNavigate("Tasks")}>
            View all →
          </button>
        </div>

        <div className="task-number">
          {pendingTasks}
          <span> pending</span>
        </div>

        <p>{completedTasks} completed</p>

      </section>

      {/* Notes */}
      <section className="right-panel-card">

        <div className="right-panel-card-heading">
          <h3>Quick notes</h3>
          <button onClick={() => onNavigate("Notes")}>
            Open →
          </button>
        </div>

        <div className="task-number">
          {savedNotes}
          <span> saved</span>
        </div>

        <p>Your ideas in one place</p>

      </section>

      {/* Integrations */}
      <section className="right-panel-card">

        <div className="right-panel-card-heading">
          <h3>Integrations</h3>
          <button onClick={() => onNavigate("Integrations")}>
            Manage →
          </button>
        </div>

        <p>{connectedServices} connected services</p>

      </section>

    </aside>
  );
}

export default RightPanel;
