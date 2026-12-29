import './RightPanel.css'

export default function RightPanel({ tasks = [], notes = [], onNavigate, user, integrations = [] }) {
  const pending = tasks.filter((task) => !task.done).length
  const connected = integrations.filter((item) => item.is_connected).length
  return (
    <aside className="right-dashboard">
      <div className="right-panel-heading"><h2>Overview</h2><span>Today</span></div>
      <section className="overview-card profile-overview"><div className="overview-card-title"><span className="mini-icon">✦</span><span>YOUR WORKSPACE</span></div><h3>Good to see you,<br />{user?.full_name?.split(' ')[0] || 'there'}.</h3><p>Your personal assistant is connected and ready to help.</p><div className="workspace-line"><span>Workspace status</span><strong><i /> Active</strong></div></section>
      <section className="overview-card"><div className="card-heading"><h3>Tasks</h3><button onClick={() => onNavigate('Tasks')}>View all →</button></div><div className="overview-number">{pending}<span> pending</span></div><p className="card-subtext">{tasks.length - pending} completed</p><div className="mini-progress"><span style={{ width: tasks.length ? `${((tasks.length - pending) / tasks.length) * 100}%` : '0%' }} /></div></section>
      <section className="overview-card"><div className="card-heading"><h3>Quick notes</h3><button onClick={() => onNavigate('Notes')}>Open →</button></div><div className="overview-number">{notes.length}<span> saved</span></div><p className="card-subtext">Your ideas in one place</p></section>
      <section className="overview-card integration-overview"><div className="card-heading"><h3>Integrations</h3><button onClick={() => onNavigate('Integrations')}>Manage →</button></div><div className="integration-status"><span className="integration-dot" /> {connected} connected services</div></section>
    </aside>
  )
}
