import './RightPanel.css'
function QuickBrandIcon({ brand, label, onClick }) {
  const icons = {
    gmail: (
      <>
        <path fill="#4285f4" d="M5 29V11l4-3 11 9 11-9 4 3v18h-6V15L20 22 11 15v14Z"/>
        <path fill="#34a853" d="M5 11 9 8l2 2v19H5Z"/>
        <path fill="#ea4335" d="m31 8 4 3v18h-6V10Z"/>
        <path fill="#fbbc04" d="m5 11 4-3 11 9-4 3Z"/>
        <path fill="#c5221f" d="m20 17 11-9 4 3-15 12Z"/>
      </>
    ),
    whatsapp: (
      <>
        <circle cx="20" cy="20" r="17" fill="#25D366"/>
        <path d="M10.5 29.5 12 24A11 11 0 1 1 16 28l-5.5 1.5Z"
          fill="none" stroke="white" strokeWidth="2.2"
          strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M15 13.5c-.6-.6-1.2-.4-1.5.1-.7.8-.7 2-.2 3.3
          1.2 2.7 3.5 5 6.3 6.2 1.3.6 2.5.4 3.3-.3
          .5-.4.5-.9.1-1.3l-2-1.5c-.4-.3-.8-.3-1.1.1l-.8.9
          c-1.3-.6-2.6-1.8-3.3-3.1l.8-.9c.3-.4.3-.7 0-1.1Z"
          fill="white"/>
      </>
    ),
    telegram: (
      <>
        <circle cx="20" cy="20" r="17" fill="#29a9e8"/>
        <path d="m8 19 23-9-5.2 21-7.1-6.2-4.1 3.2.9-7.3Z" fill="white"/>
        <path d="m15.5 20.7 11-7.4-8.7 10.5" fill="#c9eaff"/>
      </>
    ),
    youtube: (
      <>
        <rect x="3" y="9" width="34" height="22" rx="7" fill="#ff0033"/>
        <path d="m17 14 10 6-10 6Z" fill="white"/>
      </>
    ),
  };

  return (
    <button
      className={`quick-brand-icon quick-brand-${brand}`}
      type="button"
      title={`Open ${label} integrations`}
      aria-label={`Open ${label} integrations`}
      onClick={onClick}
    >
      <svg viewBox="0 0 40 40" aria-hidden="true">
        {icons[brand]}
      </svg>
      <span>{label}</span>
    </button>
  );
}

export default function RightPanel({
  tasks = [],
  notes = [],
  onNavigate,
  user,
  integrations = [],
}) {
  const pending = tasks.filter((task) => !task.done).length;
  const connected = integrations.filter((item) => item.is_connected).length;

  return (
    <aside className="right-dashboard">
      <div className="right-panel-heading">
        <h2>Overview</h2>
        <span>Today</span>
      </div>

      <section className="overview-card profile-overview">
        <div className="overview-card-title">
          <span className="mini-icon">✦</span>
          <span>YOUR WORKSPACE</span>
        </div>

        <h3>
          Good to see you,<br />
          {user?.full_name?.split(" ")[0] || "there"}.
        </h3>

        <p>Your personal assistant is connected and ready to help.</p>

        {/* 4 ta tezkor integratsiya */}
        <div className="quick-integrations">
          <QuickBrandIcon brand="gmail" label="Gmail"
            onClick={() => onNavigate("Integrations")} />
          <QuickBrandIcon brand="whatsapp" label="WhatsApp"
            onClick={() => onNavigate("Integrations")} />
          <QuickBrandIcon brand="telegram" label="Telegram"
            onClick={() => onNavigate("Integrations")} />
          <QuickBrandIcon brand="youtube" label="YouTube"
            onClick={() => onNavigate("Integrations")} />
        </div>

        <div className="workspace-line">
          <span>Workspace status</span>
          <strong><i /> Active</strong>
        </div>
      </section>

      <section className="overview-card">
        <div className="card-heading">
          <h3>Tasks</h3>
          <button onClick={() => onNavigate("Tasks")}>View all →</button>
        </div>
        <div className="overview-number">
          {pending}<span> pending</span>
        </div>
        <p className="card-subtext">{tasks.length - pending} completed</p>
        <div className="mini-progress">
          <span style={{
            width: tasks.length
              ? `${((tasks.length - pending) / tasks.length) * 100}%`
              : "0%"
          }} />
        </div>
      </section>

      <section className="overview-card">
        <div className="card-heading">
          <h3>Quick notes</h3>
          <button onClick={() => onNavigate("Notes")}>Open →</button>
        </div>
        <div className="overview-number">
          {notes.length}<span> saved</span>
        </div>
        <p className="card-subtext">Your ideas in one place</p>
      </section>

      <section className="overview-card integration-overview">
        <div className="card-heading">
          <h3>Integrations</h3>
          <button onClick={() => onNavigate("Integrations")}>
            Manage →
          </button>
        </div>
        <div className="integration-status">
          <span className="integration-dot" />
          {connected} connected services
        </div>
      </section>
    </aside>
  );
}
