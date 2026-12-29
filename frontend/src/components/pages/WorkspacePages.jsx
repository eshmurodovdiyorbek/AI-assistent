import { useMemo, useState } from 'react'
import integrationService from '../../services/integrationService'
import './WorkspacePages.css'

function formatDate(value) {
  if (!value) return '—'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? '—' : date.toLocaleString()
}

function ErrorBanner({ children }) {
  return children ? <div className="workspace-error">{children}</div> : null
}

function LoadingState() {
  return <div className="workspace-empty">Loading data...</div>
}

export function DashboardPage({ user, tasks, notes, events, integrations, onNavigate }) {
  const pendingTasks = tasks.filter((task) => !task.is_completed).length
  const completedTasks = tasks.length - pendingTasks
  const connected = integrations.filter((item) => item.is_connected).length
  const upcoming = [...events].sort((a, b) => new Date(a.start_time) - new Date(b.start_time)).slice(0, 3)

  return (
    <section className="workspace-page">
      <div className="welcome-card">
        <div><span className="eyebrow">YOUR PERSONAL WORKSPACE</span><h2>Welcome back, {user?.full_name?.split(' ')[0] || 'there'}.</h2><p>Your assistant is connected to your backend. Choose a workspace area or start a conversation.</p></div>
        <button className="primary-button" onClick={() => onNavigate('Chat')}>Open assistant <span>→</span></button>
      </div>
      <div className="workspace-stat-grid">
        <article className="workspace-stat"><span className="stat-icon blue">✓</span><span>Open tasks</span><strong>{pendingTasks}</strong><small>{completedTasks} completed</small></article>
        <article className="workspace-stat"><span className="stat-icon cyan">▤</span><span>Saved notes</span><strong>{notes.length}</strong><small>Stored in PostgreSQL</small></article>
        <article className="workspace-stat"><span className="stat-icon purple">▦</span><span>Calendar events</span><strong>{events.length}</strong><small>Personal schedule</small></article>
        <article className="workspace-stat"><span className="stat-icon green">⌘</span><span>Connected services</span><strong>{connected}</strong><small>Out of {integrations.length || 8} platforms</small></article>
      </div>
      <div className="workspace-two-columns">
        <section className="workspace-card"><div className="workspace-section-head"><div><h3>Upcoming events</h3><p>Your next calendar items</p></div><button className="text-action" onClick={() => onNavigate('Calendar')}>View calendar →</button></div>
          {upcoming.length ? upcoming.map((event) => <div className="mini-data-row" key={event.id}><span className="mini-data-icon">◷</span><div><strong>{event.title}</strong><small>{formatDate(event.start_time)}</small></div></div>) : <div className="workspace-empty compact">No calendar events yet.</div>}
        </section>
        <section className="workspace-card"><div className="workspace-section-head"><div><h3>Recent tasks</h3><p>What needs your attention</p></div><button className="text-action" onClick={() => onNavigate('Tasks')}>View tasks →</button></div>
          {tasks.slice(0, 4).length ? tasks.slice(0, 4).map((task) => <div className="mini-data-row" key={task.id}><span className={`mini-check ${task.is_completed ? 'complete' : ''}`}>{task.is_completed ? '✓' : '○'}</span><div><strong className={task.is_completed ? 'muted-strike' : ''}>{task.title}</strong><small>{task.due_date ? `Due ${formatDate(task.due_date)}` : task.is_completed ? 'Completed' : 'No due date'}</small></div></div>) : <div className="workspace-empty compact">No tasks yet.</div>}
        </section>
      </div>
    </section>
  )
}

export function TasksPage({ tasks, loading, error, onCreate, onComplete, onDelete }) {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [dueDate, setDueDate] = useState('')
  const [busy, setBusy] = useState(false)

  const submit = async (event) => {
    event.preventDefault()
    if (!title.trim()) return
    setBusy(true)
    try {
      const created = await onCreate({
        title: title.trim(),
        description: description.trim() || null,
        due_date: dueDate ? new Date(dueDate).toISOString() : null,
      })
      if (created === false) return
      setTitle('')
      setDescription('')
      setDueDate('')
    } finally {
      setBusy(false)
    }
  }

  return <section className="workspace-page workspace-card page-card">
    <div className="workspace-section-head"><div><h2>Your tasks</h2><p>Tasks are saved to your Diyorbek AI account.</p></div><span className="count-pill">{tasks.length} total</span></div>
    <ErrorBanner>{error}</ErrorBanner>
    <form className="workspace-form task-form" onSubmit={submit}>
      <div className="form-field"><label htmlFor="task-title">Task title</label><input id="task-title" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Prepare project presentation" minLength={2} maxLength={255} required /></div>
      <div className="form-field"><label htmlFor="task-description">Description</label><input id="task-description" value={description} onChange={(e) => setDescription(e.target.value)} placeholder="Optional details" maxLength={2000} /></div>
      <div className="form-field"><label htmlFor="task-due">Due date</label><input id="task-due" type="datetime-local" value={dueDate} onChange={(e) => setDueDate(e.target.value)} /></div>
      <button className="primary-button" disabled={busy}>{busy ? 'Saving...' : 'Add task +'}</button>
    </form>
    {loading ? <LoadingState /> : tasks.length === 0 ? <div className="workspace-empty">No tasks yet. Add your first task above.</div> : <div className="workspace-list">{tasks.map((task) => <article className={`task-item ${task.is_completed ? 'is-complete' : ''}`} key={task.id}>
      <button className="round-check" title={task.is_completed ? 'Completed' : 'Mark complete'} onClick={() => onComplete(task.id)} disabled={task.is_completed}>{task.is_completed ? '✓' : '○'}</button>
      <div className="task-item-main"><strong>{task.title}</strong>{task.description && <p>{task.description}</p>}<small>{task.due_date ? `Due ${formatDate(task.due_date)}` : 'No due date'}</small></div>
      <span className={`status-tag ${task.is_completed ? 'done' : 'pending'}`}>{task.is_completed ? 'Completed' : 'Open'}</span>
      <button className="icon-action danger" title="Delete task" onClick={() => onDelete(task.id)}>×</button>
    </article>)}</div>}
  </section>
}

export function NotesPage({ notes, loading, error, onCreate, onDelete }) {
  const [title, setTitle] = useState('')
  const [content, setContent] = useState('')
  const [busy, setBusy] = useState(false)

  const submit = async (event) => {
    event.preventDefault()
    if (!title.trim() || !content.trim()) return
    setBusy(true)
    try {
      const created = await onCreate({ title: title.trim(), content: content.trim() })
      if (created === false) return
      setTitle('')
      setContent('')
    } finally { setBusy(false) }
  }

  return <section className="workspace-page">
    <div className="workspace-card page-card"><div className="workspace-section-head"><div><h2>Your notes</h2><p>Save ideas and information in your account.</p></div><span className="count-pill">{notes.length} notes</span></div>
      <ErrorBanner>{error}</ErrorBanner>
      <form className="workspace-form note-form" onSubmit={submit}>
        <div className="form-field"><label htmlFor="note-title">Title</label><input id="note-title" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Note title" maxLength={255} required /></div>
        <div className="form-field"><label htmlFor="note-content">Content</label><textarea id="note-content" value={content} onChange={(e) => setContent(e.target.value)} rows={4} maxLength={10000} placeholder="Write your note..." required /></div>
        <button className="primary-button" disabled={busy}>{busy ? 'Saving...' : 'Save note +'}</button>
      </form>
    </div>
    {loading ? <LoadingState /> : <div className="server-notes-grid">{notes.length === 0 ? <div className="workspace-empty">No saved notes yet.</div> : notes.map((note) => <article className="server-note-card" key={note.id}><div className="note-card-top"><span>NOTE</span><button className="icon-action danger" onClick={() => onDelete(note.id)} title="Delete note">×</button></div><h3>{note.title}</h3><p>{note.content}</p><small>Updated {formatDate(note.updated_at)}</small></article>)}</div>}
  </section>
}

export function CalendarPage({ events, loading, error, onCreate, onDelete }) {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [startTime, setStartTime] = useState('')
  const [endTime, setEndTime] = useState('')
  const [location, setLocation] = useState('')
  const [allDay, setAllDay] = useState(false)
  const [busy, setBusy] = useState(false)
  const sorted = useMemo(() => [...events].sort((a, b) => new Date(a.start_time) - new Date(b.start_time)), [events])

  const submit = async (event) => {
    event.preventDefault()
    if (!title.trim() || !startTime) return
    setBusy(true)
    try {
      const created = await onCreate({
        title: title.trim(),
        description: description.trim() || null,
        start_time: new Date(startTime).toISOString(),
        end_time: endTime ? new Date(endTime).toISOString() : null,
        location: location.trim() || null,
        is_all_day: allDay,
      })
      if (created === false) return
      setTitle(''); setDescription(''); setStartTime(''); setEndTime(''); setLocation(''); setAllDay(false)
    } finally { setBusy(false) }
  }

  return <section className="workspace-page">
    <div className="workspace-card page-card"><div className="workspace-section-head"><div><h2>Calendar</h2><p>Create and manage events in your personal calendar.</p></div><span className="count-pill">{events.length} events</span></div>
      <ErrorBanner>{error}</ErrorBanner>
      <form className="workspace-form calendar-form" onSubmit={submit}>
        <div className="form-field"><label htmlFor="event-title">Event title</label><input id="event-title" value={title} onChange={(e) => setTitle(e.target.value)} maxLength={255} minLength={2} placeholder="Project meeting" required /></div>
        <div className="form-field"><label htmlFor="event-location">Location</label><input id="event-location" value={location} onChange={(e) => setLocation(e.target.value)} maxLength={255} placeholder="Office / Online" /></div>
        <div className="form-field"><label htmlFor="event-start">Start time</label><input id="event-start" type="datetime-local" value={startTime} onChange={(e) => setStartTime(e.target.value)} required /></div>
        <div className="form-field"><label htmlFor="event-end">End time</label><input id="event-end" type="datetime-local" value={endTime} onChange={(e) => setEndTime(e.target.value)} /></div>
        <div className="form-field full-field"><label htmlFor="event-description">Description</label><textarea id="event-description" rows={2} maxLength={2000} value={description} onChange={(e) => setDescription(e.target.value)} placeholder="Additional details" /></div>
        <label className="checkbox-field"><input type="checkbox" checked={allDay} onChange={(e) => setAllDay(e.target.checked)} /> All-day event</label>
        <button className="primary-button" disabled={busy}>{busy ? 'Saving...' : 'Create event +'}</button>
      </form>
    </div>
    {loading ? <LoadingState /> : <div className="workspace-card page-card"><div className="workspace-section-head"><div><h3>Scheduled events</h3><p>Sorted by start time</p></div></div>
      {sorted.length === 0 ? <div className="workspace-empty">No events scheduled.</div> : <div className="workspace-list">{sorted.map((event) => <article className="event-item" key={event.id}><span className="event-date-icon">◷</span><div className="task-item-main"><strong>{event.title}</strong><small>{formatDate(event.start_time)}{event.end_time ? ` – ${formatDate(event.end_time)}` : ''}</small>{event.location && <small>Location: {event.location}</small>}{event.description && <p>{event.description}</p>}</div><button className="icon-action danger" title="Delete event" onClick={() => onDelete(event.id)}>×</button></article>)}</div>}
    </div>}
  </section>
}

const platforms = [
  { id: 'gmail', name: 'Gmail', icon: '✉', description: 'Read and search your Gmail messages. OAuth connection is available.' },
  { id: 'google_calendar', name: 'Google Calendar', icon: '◷', description: 'Connect a Google Calendar account using an access token.' },
  { id: 'telegram', name: 'Telegram', icon: '➤', description: 'Connect your Telegram bot.' },
  { id: 'youtube', name: 'YouTube', icon: '▶', description: 'Connect your YouTube account.' },
  { id: 'instagram', name: 'Instagram', icon: '◎', description: 'Connect an Instagram professional account.' },
  { id: 'linkedin', name: 'LinkedIn', icon: 'in', description: 'Connect your LinkedIn account.' },
  { id: 'github', name: 'GitHub', icon: '⌘', description: 'Connect your GitHub account.' },
  { id: 'whatsapp', name: 'WhatsApp', icon: '◉', description: 'Connect WhatsApp Business.' },
]

export function IntegrationsPage({ connections, onRefresh, error }) {
  const [selected, setSelected] = useState(null)
  const [form, setForm] = useState({ account_id: '', account_name: '', access_token: '', refresh_token: '', scopes: '', expires_at: '' })
  const [busy, setBusy] = useState(false)
  const [localError, setLocalError] = useState('')
  const [notice, setNotice] = useState('')
  const connectedByPlatform = new Map(connections.map((item) => [item.platform, item]))

  const connectGmail = async () => {
    setBusy(true); setLocalError('')
    try { await integrationService.authorizeGmail() }
    catch (err) { setLocalError(err.message) }
    finally { setBusy(false) }
  }

  const submitToken = async (event) => {
    event.preventDefault()
    if (!selected) return
    setBusy(true); setLocalError(''); setNotice('')
    try {
      await integrationService.connectWithToken(selected.id, {
        account_id: form.account_id || null,
        account_name: form.account_name || null,
        access_token: form.access_token,
        refresh_token: form.refresh_token || null,
        scopes: form.scopes.split(/[ ,]+/).map((scope) => scope.trim()).filter(Boolean),
        expires_at: form.expires_at ? new Date(form.expires_at).toISOString() : null,
      })
      setSelected(null)
      setForm({ account_id: '', account_name: '', access_token: '', refresh_token: '', scopes: '', expires_at: '' })
      setNotice(`${selected.name} connection saved.`)
      await onRefresh()
    } catch (err) { setLocalError(err.message) }
    finally { setBusy(false) }
  }

  const disconnect = async (platform) => {
    if (!window.confirm(`${platform} ulanishini uzmoqchimisiz?`)) return
    setBusy(true); setLocalError('')
    try { await integrationService.disconnect(platform); await onRefresh() }
    catch (err) { setLocalError(err.message) }
    finally { setBusy(false) }
  }

  return <section className="workspace-page">
    <div className="workspace-card page-card"><div className="workspace-section-head"><div><h2>Connected services</h2><p>Connect external accounts. Tokens are sent directly to your backend and are not saved in browser storage.</p></div><button className="secondary-button" onClick={onRefresh}>Refresh status</button></div>
      <ErrorBanner>{error || localError}</ErrorBanner>
      {notice && <div className="workspace-notice">{notice}</div>}
      <div className="integration-cards">{platforms.map((platform) => {
        const connection = connectedByPlatform.get(platform.id)
        const connected = Boolean(connection?.is_connected)
        return <article className="integration-service-card" key={platform.id}>
          <div className="integration-card-head"><span className="integration-symbol">{platform.icon}</span><span className={`connection-pill ${connected ? 'connected' : ''}`}>{connected ? 'Connected' : 'Not connected'}</span></div>
          <h3>{platform.name}</h3><p>{platform.description}</p>
          {connected && <small className="connected-account">{connection.account_name || connection.account_id || 'Account linked'}</small>}
          <div className="integration-actions">
            {connected ? <button className="danger-button" disabled={busy} onClick={() => disconnect(platform.id)}>Disconnect</button> : platform.id === 'gmail' ? <button className="primary-button" disabled={busy} onClick={connectGmail}>{busy ? 'Opening...' : 'Connect with Google'}</button> : <button className="primary-button" disabled={busy} onClick={() => { setSelected(platform); setLocalError('') }}>Connect account</button>}
          </div>
        </article>
      })}</div>
      <div className="workspace-info"><strong>Gmail OAuth note</strong><p>After Google authorization, the current backend callback returns a JSON success response. Return to this page and press “Refresh status” to see the Gmail connection.</p></div>
      <div className="workspace-info"><strong>Current backend limitation</strong><p>OAuth authorize/callback is implemented for Gmail only. Other listed platforms currently use the backend token-connect endpoint; provider-specific OAuth flows still need to be built.</p></div>
    </div>

    {selected && <div className="modal-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) setSelected(null) }}>
      <section className="workspace-modal" role="dialog" aria-modal="true" aria-labelledby="token-modal-title">
        <div className="workspace-section-head"><div><h2 id="token-modal-title">Connect {selected.name}</h2><p>Enter credentials issued by the provider.</p></div><button className="icon-action" onClick={() => setSelected(null)}>×</button></div>
        <form className="workspace-form modal-form" onSubmit={submitToken}>
          <label>Account ID<input value={form.account_id} onChange={(e) => setForm({ ...form, account_id: e.target.value })} /></label>
          <label>Account name<input value={form.account_name} onChange={(e) => setForm({ ...form, account_name: e.target.value })} /></label>
          <label>Access token<input type="password" autoComplete="off" value={form.access_token} onChange={(e) => setForm({ ...form, access_token: e.target.value })} required /></label>
          <label>Refresh token (optional)<input type="password" autoComplete="off" value={form.refresh_token} onChange={(e) => setForm({ ...form, refresh_token: e.target.value })} /></label>
          <label>Scopes (space-separated)<input value={form.scopes} onChange={(e) => setForm({ ...form, scopes: e.target.value })} placeholder="scope.one scope.two" /></label>
          <label>Token expiry (optional)<input type="datetime-local" value={form.expires_at} onChange={(e) => setForm({ ...form, expires_at: e.target.value })} /></label>
          {localError && <ErrorBanner>{localError}</ErrorBanner>}
          <div className="modal-actions"><button type="button" className="secondary-button" onClick={() => setSelected(null)}>Cancel</button><button type="submit" className="primary-button" disabled={busy}>{busy ? 'Connecting...' : 'Save connection'}</button></div>
        </form>
      </section>
    </div>}
  </section>
}

export function NotificationsPage({ notifications, loading, error, onRead, onReadAll, onDelete }) {
  return <section className="workspace-page workspace-card page-card">
    <div className="workspace-section-head"><div><h2>Notifications</h2><p>Updates and reminders from your assistant.</p></div><button className="secondary-button" onClick={onReadAll}>Mark all as read</button></div>
    <ErrorBanner>{error}</ErrorBanner>
    {loading ? <LoadingState /> : notifications.length === 0 ? <div className="workspace-empty">You have no notifications.</div> : <div className="workspace-list">{notifications.map((item) => <article className={`notification-item ${item.is_read ? '' : 'unread'}`} key={item.id}><span className="notification-dot"/><div className="task-item-main"><strong>{item.title}</strong><p>{item.message}</p><small>{item.notification_type} · {formatDate(item.created_at)}</small></div><div className="notification-actions">{!item.is_read && <button className="text-action" onClick={() => onRead(item.id)}>Mark read</button>}<button className="icon-action danger" onClick={() => onDelete(item.id)}>×</button></div></article>)}</div>}
  </section>
}

export function SettingsPage({ user, onSave, onLogout }) {
  const [fullName, setFullName] = useState(user?.full_name || '')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const save = async (event) => {
    event.preventDefault(); setBusy(true); setError(''); setNotice('')
    try { await onSave({ full_name: fullName.trim() }); setNotice('Profile updated.') }
    catch (err) { setError(err.message) }
    finally { setBusy(false) }
  }

  return <section className="workspace-page workspace-card page-card settings-page">
    <div className="workspace-section-head"><div><h2>Account settings</h2><p>Update your profile details and manage your session.</p></div></div>
    <ErrorBanner>{error}</ErrorBanner>{notice && <div className="workspace-notice">{notice}</div>}
    <form className="workspace-form settings-form" onSubmit={save}>
      <label>Full name<input value={fullName} onChange={(e) => setFullName(e.target.value)} minLength={2} maxLength={150} required /></label>
      <label>Phone number<input value={user?.phone || ''} disabled /></label>
      <label>Email address<input value={user?.email || ''} disabled /></label>
      <div className="settings-meta"><span>Phone verified</span><strong>{user?.phone_verified ? 'Yes' : 'No'}</strong></div>
      <div className="settings-meta"><span>Email verified</span><strong>{user?.email_verified ? 'Yes' : 'No'}</strong></div>
      <button className="primary-button" type="submit" disabled={busy}>{busy ? 'Saving...' : 'Save profile'}</button>
    </form>
    <div className="settings-danger-zone"><div><strong>Sign out</strong><p>End your current Diyorbek AI session on this device.</p></div><button className="danger-button" onClick={onLogout}>Log out</button></div>
  </section>
}
