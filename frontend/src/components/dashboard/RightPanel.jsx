import './RightPanel.css'

export default function RightPanel({ tasks = [], notes = [], onNavigate }) {
  const pending = tasks.filter(task => !task.done).length
  return <aside className="right-dashboard">
    <div className="right-panel-heading"><h2>Overview</h2><span>Today</span></div>
    <section className="overview-card profile-overview"><div className="overview-card-title"><span className="mini-icon">✦</span><span>YOUR WORKSPACE</span></div><h3>Good to see you,<br />Diyorbek.</h3><p>Your personal assistant is ready to help.</p><div className="workspace-line"><span>Workspace status</span><strong><i /> Active</strong></div></section>
    <section className="overview-card"><div className="card-heading"><h3>Today's tasks</h3><button onClick={() => onNavigate('Tasks')}>View all →</button></div><div className="overview-number">{pending}<span> pending</span></div><p className="card-subtext">{tasks.length ? `${tasks.filter(t => t.done).length} completed` : 'No tasks added yet'}</p><div className="mini-progress"><span style={{ width: tasks.length ? `${(tasks.filter(t => t.done).length / tasks.length) * 100}%` : '0%' }} /></div></section>
    <section className="overview-card"><div className="card-heading"><h3>Quick notes</h3><button onClick={() => onNavigate('Notes')}>Open →</button></div><div className="overview-number">{notes.length}<span> saved</span></div><p className="card-subtext">Your ideas in one place</p></section>
    <section className="overview-card integration-overview"><div className="card-heading"><h3>Integrations</h3><button onClick={() => onNavigate('Integrations')}>Manage →</button></div><div className="integration-status"><span className="integration-dot" /> No services connected yet</div></section>
  </aside>
}
