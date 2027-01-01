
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
  const upcoming = [...events]
    .sort((a, b) => new Date(a.start_time) - new Date(b.start_time))
    .slice(0, 3)

  return (
    <section className="workspace-page">
      <div className="welcome-card">
        <div>
          <span className="eyebrow">YOUR PERSONAL WORKSPACE</span>
          <h2>Welcome back, {user?.full_name?.split(' ')[0] || 'there'}.</h2>
          <p>Your assistant is connected to your backend. Choose a workspace area or start a conversation.</p>
        </div>
        <button className="primary-button" onClick={() => onNavigate('Chat')}>
          Open assistant <span>→</span>
        </button>
      </div>

      <div className="workspace-stat-grid">
        <article className="workspace-stat">
          <span className="stat-icon blue">✓</span>
          <span>Open tasks</span>
          <strong>{pendingTasks}</strong>
          <small>{completedTasks} completed</small>
        </article>
        <article className="workspace-stat">
          <span className="stat-icon cyan">▤</span>
          <span>Saved notes</span>
          <strong>{notes.length}</strong>
          <small>Stored in PostgreSQL</small>
        </article>
        <article className="workspace-stat">
          <span className="stat-icon purple">▦</span>
          <span>Calendar events</span>
          <strong>{events.length}</strong>
          <small>Personal schedule</small>
        </article>
        <article className="workspace-stat">
          <span className="stat-icon green">⌘</span>
          <span>Connected services</span>
          <strong>{connected}</strong>
          <small>Out of {integrations.length || 8} platforms</small>
        </article>
      </div>

      <div className="workspace-two-columns">
        <section className="workspace-card">
          <div className="workspace-section-head">
            <div>
              <h3>Upcoming events</h3>
              <p>Your next calendar items</p>
            </div>
            <button className="text-action" onClick={() => onNavigate('Calendar')}>
              View calendar →
            </button>
          </div>

          {upcoming.length
            ? upcoming.map((event) => (
                <div className="mini-data-row" key={event.id}>
                  <span className="mini-data-icon">◷</span>
                  <div>
                    <strong>{event.title}</strong>
                    <small>{formatDate(event.start_time)}</small>
                  </div>
                </div>
              ))
            : <div className="workspace-empty compact">No calendar events yet.</div>}
        </section>

        <section className="workspace-card">
          <div className="workspace-section-head">
            <div>
              <h3>Recent tasks</h3>
              <p>What needs your attention</p>
            </div>
            <button className="text-action" onClick={() => onNavigate('Tasks')}>
              View tasks →
            </button>
          </div>

          {tasks.slice(0, 4).length
            ? tasks.slice(0, 4).map((task) => (
                <div className="mini-data-row" key={task.id}>
                  <span className={`mini-check ${task.is_completed ? 'complete' : ''}`}>
                    {task.is_completed ? '✓' : '○'}
                  </span>
                  <div>
                    <strong className={task.is_completed ? 'muted-strike' : ''}>
                      {task.title}
                    </strong>
                    <small>
                      {task.due_date
                        ? `Due ${formatDate(task.due_date)}`
                        : task.is_completed ? 'Completed' : 'No due date'}
                    </small>
                  </div>
                </div>
              ))
            : <div className="workspace-empty compact">No tasks yet.</div>}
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

  return (
    <section className="workspace-page workspace-card page-card">
      <div className="workspace-section-head">
        <div>
          <h2>Your tasks</h2>
          <p>Tasks are saved to your Diyorbek AI account.</p>
        </div>
        <span className="count-pill">{tasks.length} total</span>
      </div>

      <ErrorBanner>{error}</ErrorBanner>

      <form className="workspace-form task-form" onSubmit={submit}>
        <div className="form-field">
          <label htmlFor="task-title">Task title</label>
          <input
            id="task-title"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Prepare project presentation"
            minLength={2}
            maxLength={255}
            required
          />
        </div>

        <div className="form-field">
          <label htmlFor="task-description">Description</label>
          <input
            id="task-description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Optional details"
            maxLength={2000}
          />
        </div>

        <div className="form-field">
          <label htmlFor="task-due">Due date</label>
          <input
            id="task-due"
            type="datetime-local"
            value={dueDate}
            onChange={(e) => setDueDate(e.target.value)}
          />
        </div>

        <button className="primary-button" disabled={busy}>
          {busy ? 'Saving...' : 'Add task +'}
        </button>
      </form>

      {loading ? (
        <LoadingState />
      ) : tasks.length === 0 ? (
        <div className="workspace-empty">No tasks yet. Add your first task above.</div>
      ) : (
        <div className="workspace-list">
          {tasks.map((task) => (
            <article
              className={`task-item ${task.is_completed ? 'is-complete' : ''}`}
              key={task.id}
            >
              <button
                className="round-check"
                title={task.is_completed ? 'Completed' : 'Mark complete'}
                onClick={() => onComplete(task.id)}
                disabled={task.is_completed}
              >
                {task.is_completed ? '✓' : '○'}
              </button>

              <div className="task-item-main">
                <strong>{task.title}</strong>
                {task.description && <p>{task.description}</p>}
                <small>
                  {task.due_date ? `Due ${formatDate(task.due_date)}` : 'No due date'}
                </small>
              </div>

              <span className={`status-tag ${task.is_completed ? 'done' : 'pending'}`}>
                {task.is_completed ? 'Completed' : 'Open'}
              </span>

              <button
                className="icon-action danger"
                title="Delete task"
                onClick={() => onDelete(task.id)}
              >
                ×
              </button>
            </article>
          ))}
        </div>
      )}
    </section>
  )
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
      const created = await onCreate({
        title: title.trim(),
        content: content.trim(),
      })

      if (created === false) return

      setTitle('')
      setContent('')
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="workspace-page">
      <div className="workspace-card page-card">
        <div className="workspace-section-head">
          <div>
            <h2>Your notes</h2>
            <p>Save ideas and information in your account.</p>
          </div>
          <span className="count-pill">{notes.length} notes</span>
        </div>

        <ErrorBanner>{error}</ErrorBanner>

        <form className="workspace-form note-form" onSubmit={submit}>
          <div className="form-field">
            <label htmlFor="note-title">Title</label>
            <input
              id="note-title"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Note title"
              maxLength={255}
              required
            />
          </div>

          <div className="form-field">
            <label htmlFor="note-content">Content</label>
            <textarea
              id="note-content"
              value={content}
              onChange={(e) => setContent(e.target.value)}
              rows={4}
              maxLength={10000}
              placeholder="Write your note..."
              required
            />
          </div>

          <button className="primary-button" disabled={busy}>
            {busy ? 'Saving...' : 'Save note +'}
          </button>
        </form>
      </div>

      {loading ? (
        <LoadingState />
      ) : (
        <div className="server-notes-grid">
          {notes.length === 0 ? (
            <div className="workspace-empty">No saved notes yet.</div>
          ) : (
            notes.map((note) => (
              <article className="server-note-card" key={note.id}>
                <div className="note-card-top">
                  <span>NOTE</span>
                  <button
                    className="icon-action danger"
                    onClick={() => onDelete(note.id)}
                    title="Delete note"
                  >
                    ×
                  </button>
                </div>
                <h3>{note.title}</h3>
                <p>{note.content}</p>
                <small>Updated {formatDate(note.updated_at)}</small>
              </article>
            ))
          )}
        </div>
      )}
    </section>
  )
}

export function CalendarPage({ events, loading, error, onCreate, onDelete }) {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [startTime, setStartTime] = useState('')
  const [endTime, setEndTime] = useState('')
  const [location, setLocation] = useState('')
  const [allDay, setAllDay] = useState(false)
  const [busy, setBusy] = useState(false)

  const sorted = useMemo(
    () => [...events].sort((a, b) => new Date(a.start_time) - new Date(b.start_time)),
    [events]
  )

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

      setTitle('')
      setDescription('')
      setStartTime('')
      setEndTime('')
      setLocation('')
      setAllDay(false)
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="workspace-page">
      <div className="workspace-card page-card">
        <div className="workspace-section-head">
          <div>
            <h2>Calendar</h2>
            <p>Create and manage events in your personal calendar.</p>
          </div>
          <span className="count-pill">{events.length} events</span>
        </div>

        <ErrorBanner>{error}</ErrorBanner>

        <form className="workspace-form calendar-form" onSubmit={submit}>
          <div className="form-field">
            <label htmlFor="event-title">Event title</label>
            <input
              id="event-title"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              maxLength={255}
              minLength={2}
              placeholder="Project meeting"
              required
            />
          </div>

          <div className="form-field">
            <label htmlFor="event-location">Location</label>
            <input
              id="event-location"
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              maxLength={255}
              placeholder="Office / Online"
            />
          </div>

          <div className="form-field">
            <label htmlFor="event-start">Start time</label>
            <input
              id="event-start"
              type="datetime-local"
              value={startTime}
              onChange={(e) => setStartTime(e.target.value)}
              required
            />
          </div>

          <div className="form-field">
            <label htmlFor="event-end">End time</label>
            <input
              id="event-end"
              type="datetime-local"
              value={endTime}
              onChange={(e) => setEndTime(e.target.value)}
            />
          </div>

          <div className="form-field full-field">
            <label htmlFor="event-description">Description</label>
            <textarea
              id="event-description"
              rows={2}
              maxLength={2000}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Additional details"
            />
          </div>

          <label className="checkbox-field">
            <input
              type="checkbox"
              checked={allDay}
              onChange={(e) => setAllDay(e.target.checked)}
            />
            All-day event
          </label>

          <button className="primary-button" disabled={busy}>
            {busy ? 'Saving...' : 'Create event +'}
          </button>
        </form>
      </div>

      {loading ? (
        <LoadingState />
      ) : (
        <div className="workspace-card page-card">
          <div className="workspace-section-head">
            <div>
              <h3>Scheduled events</h3>
              <p>Sorted by start time</p>
            </div>
          </div>

          {sorted.length === 0 ? (
            <div className="workspace-empty">No events scheduled.</div>
          ) : (
            <div className="workspace-list">
              {sorted.map((event) => (
                <article className="event-item" key={event.id}>
                  <span className="event-date-icon">◷</span>
                  <div className="task-item-main">
                    <strong>{event.title}</strong>
                    <small>
                      {formatDate(event.start_time)}
                      {event.end_time ? ` – ${formatDate(event.end_time)}` : ''}
                    </small>
                    {event.location && <small>Location: {event.location}</small>}
                    {event.description && <p>{event.description}</p>}
                  </div>
                  <button
                    className="icon-action danger"
                    title="Delete event"
                    onClick={() => onDelete(event.id)}
                  >
                    ×
                  </button>
                </article>
              ))}
            </div>
          )}
        </div>
      )}
    </section>
  )
}

const platforms = [
  {
    id: 'gmail',
    name: 'Gmail',
    brand: 'gmail',
    description: 'Read and search your Gmail messages. OAuth connection is available.',
  },
  {
    id: 'google_calendar',
    name: 'Google Calendar',
    brand: 'calendar',
    description: 'Connect a Google Calendar account using an access token.',
  },
  {
    id: 'telegram',
    name: 'Telegram',
    brand: 'telegram',
    description: 'Connect your Telegram bot.',
  },
  {
    id: 'youtube',
    name: 'YouTube',
    brand: 'youtube',
    description: 'Connect your YouTube account.',
  },
  {
    id: 'instagram',
    name: 'Instagram',
    brand: 'instagram',
    description: 'Connect an Instagram professional account.',
  },
  {
    id: 'linkedin',
    name: 'LinkedIn',
    brand: 'linkedin',
    description: 'Connect your LinkedIn account.',
  },
  {
    id: 'github',
    name: 'GitHub',
    brand: 'github',
    description: 'Connect your GitHub account.',
  },
  {
    id: 'whatsapp',
    name: 'WhatsApp',
    brand: 'whatsapp',
    description: 'Connect WhatsApp Business.',
  },
]

function BrandMark({ brand }) {
  const common = {
    viewBox: '0 0 40 40',
    role: 'img',
    'aria-hidden': true,
  }

  const marks = {
    gmail: (
      <svg {...common}>
        <path fill="#4285f4" d="M5 29V11l4-3 11 9 11-9 4 3v18h-6V15L20 22 11 15v14Z" />
        <path fill="#34a853" d="M5 11 9 8l2 2v19H5Z" />
        <path fill="#ea4335" d="M31 8l4 3v18h-6V10Z" />
        <path fill="#fbbc04" d="m5 11 4-3 11 9-4 3Z" />
        <path fill="#c5221f" d="m20 17 11-9 4 3-15 12Z" />
      </svg>
    ),

    calendar: (
      <svg {...common}>
        <rect x="6" y="8" width="28" height="27" rx="5" fill="#fff" />
        <path d="M6 13a5 5 0 0 1 5-5h18a5 5 0 0 1 5 5v4H6Z" fill="#4285f4" />
        <path d="M13 5v7M27 5v7" stroke="#4285f4" strokeWidth="3" strokeLinecap="round" />
        <text x="20" y="29" textAnchor="middle" fontSize="14" fontWeight="700" fill="#4285f4">
          31
        </text>
      </svg>
    ),

    telegram: (
      <svg {...common}>
        <circle cx="20" cy="20" r="17" fill="#29a9e8" />
        <path d="m9 19 21-8-5 20-7-6-4 3 1-7Z" fill="#fff" />
        <path d="m15 21 11-7-8 10" fill="#c9eaff" />
      </svg>
    ),

    youtube: (
      <svg {...common}>
        <rect x="3" y="9" width="34" height="22" rx="7" fill="#ff0033" />
        <path d="m17 14 10 6-10 6Z" fill="#fff" />
      </svg>
    ),

    instagram: (
      <svg {...common}>
        <defs>
          <linearGradient id="ig-gradient" x1="0" y1="1" x2="1" y2="0">
            <stop stopColor="#ffca45" />
            <stop offset=".48" stopColor="#ed397b" />
            <stop offset="1" stopColor="#7846d8" />
          </linearGradient>
        </defs>
        <rect x="4" y="4" width="32" height="32" rx="10" fill="url(#ig-gradient)" />
        <rect x="11" y="11" width="18" height="18" rx="6" fill="none" stroke="white" strokeWidth="2.5" />
        <circle cx="20" cy="20" r="4.2" fill="none" stroke="white" strokeWidth="2.5" />
        <circle cx="27" cy="13" r="1.7" fill="white" />
      </svg>
    ),

    linkedin: (
      <svg {...common}>
        <rect x="4" y="4" width="32" height="32" rx="5" fill="#0a66c2" />
        <path
          fill="#fff"
          d="M11 16h4v13h-4zm2-6a2.3 2.3 0 1 1 0 4.6 2.3 2.3 0 0 1 0-4.6M18 16h4v1.8c.7-1.3 2-2.2 4.1-2.2 4.1 0 4.9 2.6 4.9 6V29h-4v-6.6c0-1.6 0-3.6-2.2-3.6s-2.6 1.7-2.6 3.5V29h-4Z"
        />
      </svg>
    ),

    github: (
      <svg {...common}>
        <path
          fill="#e8eef8"
          d="M20 3a17 17 0 0 0-5.4 33.1c.9.2 1.2-.4 1.2-.8v-3.1c-4.9 1.1-5.9-2.1-5.9-2.1-.8-2-2-2.5-2-2.5-1.6-1.1.1-1.1.1-1.1 1.8.1 2.7 1.8 2.7 1.8 1.6 2.7 4.1 1.9 5.1 1.5.2-1.1.6-1.9 1.1-2.3-3.9-.4-8-2-8-8.6 0-1.9.7-3.4 1.8-4.6-.2-.4-.8-2.2.2-4.5 0 0 1.5-.5 4.7 1.8a16 16 0 0 1 8.6 0c3.2-2.3 4.7-1.8 4.7-1.8 1 2.3.4 4.1.2 4.5 1.1 1.2 1.8 2.7 1.8 4.6 0 6.6-4.1 8.2-8 8.6.6.5 1.2 1.5 1.2 3v4.8c0 .4.3 1 1.2.8A17 17 0 0 0 20 3Z"
        />
      </svg>
    ),

    // WhatsApp: SVG marks obyektining qiymati.
    // Bu yerda ortiqcha qavs yoki ) yo'q.
    whatsapp: (
      <svg {...common}>
        <circle cx="20" cy="20" r="18" fill="#25D366" />
        <path
          d="M10.4 29.5l1.4-5.2a11.1 11.1 0 1 1 4 3.9l-5.4 1.3Z"
          fill="none"
          stroke="#fff"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <path
          d="M15.1 13.2c-.5-.5-1.1-.4-1.5.1-.7.8-.8 2-.3 3.2
          1.1 2.7 3.5 5.1 6.2 6.2 1.3.6 2.5.4 3.3-.3
          .5-.4.5-.9.1-1.3l-1.8-1.4c-.4-.3-.8-.3-1.1.1l-.8.9
          c-1.3-.6-2.5-1.8-3.2-3l.8-.9c.3-.4.3-.7 0-1.1Z"
          fill="#fff"
        />
      </svg>
    ),
  }

  return (
    <span className={`integration-brand brand-${brand}`}>
      {marks[brand]}
    </span>
  )
}

export function IntegrationsPage({ connections = [], onRefresh, error }) {
  const [selected, setSelected] = useState(null)
  const [form, setForm] = useState({
    account_id: '',
    account_name: '',
    access_token: '',
    refresh_token: '',
    scopes: '',
    expires_at: '',
  })
  const [busy, setBusy] = useState(false)
  const [localError, setLocalError] = useState('')
  const [notice, setNotice] = useState('')

  const connectedByPlatform = new Map(
    connections.map((item) => [item.platform, item])
  )

  const connectGmail = async () => {
    setBusy(true)
    setLocalError('')

    try {
      await integrationService.authorizeGmail()
    } catch (err) {
      setLocalError(err.message)
    } finally {
      setBusy(false)
    }
  }

  const submitToken = async (event) => {
    event.preventDefault()
    if (!selected) return

    setBusy(true)
    setLocalError('')
    setNotice('')

    try {
      await integrationService.connectWithToken(selected.id, {
        account_id: form.account_id || null,
        account_name: form.account_name || null,
        access_token: form.access_token,
        refresh_token: form.refresh_token || null,
        scopes: form.scopes
          .split(/[ ,]+/)
          .map((scope) => scope.trim())
          .filter(Boolean),
        expires_at: form.expires_at
          ? new Date(form.expires_at).toISOString()
          : null,
      })

      setNotice(`${selected.name} connection saved.`)
      setSelected(null)
      setForm({
        account_id: '',
        account_name: '',
        access_token: '',
        refresh_token: '',
        scopes: '',
        expires_at: '',
      })

      await onRefresh()
    } catch (err) {
      setLocalError(err.message)
    } finally {
      setBusy(false)
    }
  }

  const disconnect = async (platform) => {
    if (!window.confirm(`${platform} ulanishini uzmoqchimisiz?`)) return

    setBusy(true)
    setLocalError('')

    try {
      await integrationService.disconnect(platform)
      await onRefresh()
    } catch (err) {
      setLocalError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="workspace-page integrations-page">
      <div className="workspace-card page-card integrations-shell">
        <div className="workspace-section-head integrations-heading">
          <div>
            <span className="eyebrow">YOUR DIGITAL WORKSPACE</span>
            <h2>Connected services</h2>
            <p>Bring your everyday tools together with Diyorbek AI.</p>
          </div>

          <button className="secondary-button" onClick={onRefresh}>
            ↻ &nbsp;Refresh status
          </button>
        </div>

        <ErrorBanner>{error || localError}</ErrorBanner>

        {notice && <div className="workspace-notice">{notice}</div>}

        <div className="integration-cards">
          {platforms.map((platform) => {
            const connection = connectedByPlatform.get(platform.id)
            const connected = Boolean(connection?.is_connected)

            return (
              <article className="integration-service-card" key={platform.id}>
                <div className="integration-card-head">
                  <BrandMark brand={platform.brand} />
                  <span className={`connection-pill ${connected ? 'connected' : ''}`}>
                    {connected ? 'Connected' : 'Not connected'}
                  </span>
                </div>

                <h3>{platform.name}</h3>
                <p>{platform.description}</p>

                {connected && (
                  <small className="connected-account">
                    {connection.account_name || connection.account_id || 'Account linked'}
                  </small>
                )}

                <div className="integration-actions">
                  {connected ? (
                    <button
                      className="danger-button"
                      disabled={busy}
                      onClick={() => disconnect(platform.id)}
                    >
                      Disconnect
                    </button>
                  ) : platform.id === 'gmail' ? (
                    <button
                      className="primary-button"
                      disabled={busy}
                      onClick={connectGmail}
                    >
                      {busy ? 'Opening...' : 'Connect with Google'}
                    </button>
                  ) : (
                    <button
                      className="primary-button"
                      disabled={busy}
                      onClick={() => {
                        setSelected(platform)
                        setLocalError('')
                      }}
                    >
                      Connect account
                    </button>
                  )}
                </div>
              </article>
            )
          })}
        </div>

        <div className="workspace-info">
          <strong>Gmail OAuth note</strong>
          <p>
            After Google authorization, the current backend callback returns a JSON
            success response. Return to this page and press “Refresh status” to see
            the Gmail connection.
          </p>
        </div>

        <div className="workspace-info">
          <strong>Current backend limitation</strong>
          <p>
            OAuth authorize/callback is implemented for Gmail only. Other listed
            platforms currently use the backend token-connect endpoint;
            provider-specific OAuth flows still need to be built.
          </p>
        </div>
      </div>

      {selected && (
        <div
          className="modal-backdrop"
          role="presentation"
          onMouseDown={(event) => {
            if (event.target === event.currentTarget) setSelected(null)
          }}
        >
          <section
            className="workspace-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="token-modal-title"
          >
            <div className="workspace-section-head">
              <div>
                <h2 id="token-modal-title">Connect {selected.name}</h2>
                <p>Enter credentials issued by the provider.</p>
              </div>
              <button className="icon-action" onClick={() => setSelected(null)}>
                ×
              </button>
            </div>

            <form className="workspace-form modal-form" onSubmit={submitToken}>
              <label>
                Account ID
                <input
                  value={form.account_id}
                  onChange={(e) => setForm({ ...form, account_id: e.target.value })}
                />
              </label>

              <label>
                Account name
                <input
                  value={form.account_name}
                  onChange={(e) => setForm({ ...form, account_name: e.target.value })}
                />
              </label>

              <label>
                Access token
                <input
                  type="password"
                  autoComplete="off"
                  value={form.access_token}
                  onChange={(e) => setForm({ ...form, access_token: e.target.value })}
                  required
                />
              </label>

              <label>
                Refresh token (optional)
                <input
                  type="password"
                  autoComplete="off"
                  value={form.refresh_token}
                  onChange={(e) => setForm({ ...form, refresh_token: e.target.value })}
                />
              </label>

              <label>
                Scopes (space-separated)
                <input
                  value={form.scopes}
                  onChange={(e) => setForm({ ...form, scopes: e.target.value })}
                  placeholder="scope.one scope.two"
                />
              </label>

              <label>
                Token expiry (optional)
                <input
                  type="datetime-local"
                  value={form.expires_at}
                  onChange={(e) => setForm({ ...form, expires_at: e.target.value })}
                />
              </label>

              {localError && <ErrorBanner>{localError}</ErrorBanner>}

              <div className="modal-actions">
                <button
                  type="button"
                  className="secondary-button"
                  onClick={() => setSelected(null)}
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  className="primary-button"
                  disabled={busy}
                >
                  {busy ? 'Connecting...' : 'Save connection'}
                </button>
              </div>
            </form>
          </section>
        </div>
      )}
    </section>
  )
}

export function NotificationsPage({
  notifications,
  loading,
  error,
  onRead,
  onReadAll,
  onDelete,
}) {
  return (
    <section className="workspace-page workspace-card page-card">
      <div className="workspace-section-head">
        <div>
          <h2>Notifications</h2>
          <p>Updates and reminders from your assistant.</p>
        </div>
        <button className="secondary-button" onClick={onReadAll}>
          Mark all as read
        </button>
      </div>

      <ErrorBanner>{error}</ErrorBanner>

      {loading ? (
        <LoadingState />
      ) : notifications.length === 0 ? (
        <div className="workspace-empty">You have no notifications.</div>
      ) : (
        <div className="workspace-list">
          {notifications.map((item) => (
            <article
              className={`notification-item ${item.is_read ? '' : 'unread'}`}
              key={item.id}
            >
              <span className="notification-dot" />

              <div className="task-item-main">
                <strong>{item.title}</strong>
                <p>{item.message}</p>
                <small>
                  {item.notification_type} · {formatDate(item.created_at)}
                </small>
              </div>

              <div className="notification-actions">
                {!item.is_read && (
                  <button className="text-action" onClick={() => onRead(item.id)}>
                    Mark read
                  </button>
                )}
                <button
                  className="icon-action danger"
                  onClick={() => onDelete(item.id)}
                >
                  ×
                </button>
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  )
}

export function SettingsPage({ user, onSave, onLogout }) {
  const [fullName, setFullName] = useState(user?.full_name || '')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const save = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError('')
    setNotice('')

    try {
      await onSave({ full_name: fullName.trim() })
      setNotice('Profile updated.')
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="workspace-page workspace-card page-card settings-page">
      <div className="workspace-section-head">
        <div>
          <h2>Account settings</h2>
          <p>Update your profile details and manage your session.</p>
        </div>
      </div>

      <ErrorBanner>{error}</ErrorBanner>
      {notice && <div className="workspace-notice">{notice}</div>}

      <form className="workspace-form settings-form" onSubmit={save}>
        <label>
          Full name
          <input
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            minLength={2}
            maxLength={150}
            required
          />
        </label>

        <label>
          Phone number
          <input value={user?.phone || ''} disabled />
        </label>

        <label>
          Email address
          <input value={user?.email || ''} disabled />
        </label>

        <div className="settings-meta">
          <span>Phone verified</span>
          <strong>{user?.phone_verified ? 'Yes' : 'No'}</strong>
        </div>

        <div className="settings-meta">
          <span>Email verified</span>
          <strong>{user?.email_verified ? 'Yes' : 'No'}</strong>
        </div>

        <button className="primary-button" type="submit" disabled={busy}>
          {busy ? 'Saving...' : 'Save profile'}
        </button>
      </form>

      <div className="settings-danger-zone">
        <div>
          <strong>Sign out</strong>
          <p>End your current Diyorbek AI session on this device.</p>
        </div>
        <button className="danger-button" onClick={onLogout}>
          Log out
        </button>
      </div>
    </section>
  )
}
